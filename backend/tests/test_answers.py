"""The API, the jobs and the pipeline together, on a real MongoDB with a fake Claude."""

import asyncio
from collections.abc import AsyncIterator
from uuid import uuid4

import httpx
import pytest
from fastapi import FastAPI

from app.api import router
from app.claude import ClaudeError
from app.db import Database, Store
from app.jobs import Jobs
from app.models import Turn
from app.pipeline import Pipeline
from tests.conftest import FakeClaude, article, make_trials, trials_down, trials_ok


class Api:
    def __init__(self, db: Database, store: Store, claude: FakeClaude) -> None:
        self.db, self.store, self.claude = db, store, claude
        self.trials_handler = trials_ok
        self.jobs = self.new_jobs()
        self.app = FastAPI()
        self.app.include_router(router)
        self.app.state.store, self.app.state.jobs = store, self.jobs
        self.http = httpx.AsyncClient(transport=httpx.ASGITransport(self.app), base_url="http://test")

    def new_jobs(self) -> Jobs:
        trials = make_trials(self.db, lambda request: self.trials_handler(request))
        return Jobs(self.store, Pipeline(self.db, self.store, self.claude, trials))

    async def ask(
        self, chat_id: str, question: str = "Does it help?", turn_id: str | None = None
    ) -> httpx.Response:
        body = {"id": turn_id or str(uuid4()), "question": question}
        return await self.http.post(f"/api/chats/{chat_id}/turns", json=body)

    async def finished(self, turn_id: str) -> Turn:
        async with asyncio.timeout(5):
            while True:
                turn = await self.store.get_turn(turn_id)
                assert turn
                if not turn.active:
                    return turn
                await asyncio.sleep(0.01)

    async def answer(self, chat_id: str | None = None) -> Turn:
        response = await self.ask(chat_id or str(uuid4()))
        assert response.status_code == 202
        return await self.finished(response.json()["id"])


@pytest.fixture
async def api(db: Database, store: Store, claude: FakeClaude) -> AsyncIterator[Api]:
    await db["articles"].insert_many(
        [
            article("1", "Temozolomide with radiotherapy in newly diagnosed patients"),
            article("2", "Radiotherapy plus temozolomide in older adults"),
        ]
    )
    api = Api(db, store, claude)
    yield api
    await api.jobs.close()
    await api.http.aclose()


async def test_full_answer_is_saved(api: Api) -> None:
    turn = await api.answer()
    assert turn.answer_text == "Yes, it helps."
    assert turn.bottom_line.supported
    # The cited paper comes first with its number. The other is kept, without one.
    assert [(s.pmid, s.number) for s in turn.studies.items] == [("2", 1), ("1", None)]
    assert [(t.nct_id, t.reason) for t in turn.trials.items] == [("NCT1", "Same treatment.")]
    assert turn.trials.available == 2


async def test_question_is_saved_before_the_answer_exists(api: Api, claude: FakeClaude) -> None:
    claude.write_gate = asyncio.Event()
    chat_id = str(uuid4())
    turn_id = (await api.ask(chat_id)).json()["id"]
    async with asyncio.timeout(5):
        while True:  # partial text can be read while the answer is still being written
            turn = (await api.http.get(f"/api/chats/{chat_id}")).json()["turns"][0]
            if turn["bottom_line"]["segments"]:
                break
            await asyncio.sleep(0.01)
    assert turn["active"]
    assert turn["bottom_line"]["segments"][0]["text"] == "Yes"
    claude.write_gate.set()
    assert (await api.finished(turn_id)).bottom_line.status == "done"


async def test_sending_the_same_question_twice_runs_it_once(api: Api, claude: FakeClaude) -> None:
    chat_id, turn_id = str(uuid4()), str(uuid4())
    responses = await asyncio.gather(*(api.ask(chat_id, turn_id=turn_id) for _ in range(3)))
    assert sorted(r.status_code for r in responses) == [200, 200, 202]
    await api.finished(turn_id)
    assert claude.calls.count("understand") == 1


async def test_one_answer_at_a_time_per_chat(api: Api, claude: FakeClaude) -> None:
    claude.write_gate = asyncio.Event()
    chat_id = str(uuid4())
    responses = await asyncio.gather(*(api.ask(chat_id, f"Question {n}?") for n in range(3)))
    assert sorted(r.status_code for r in responses) == [202, 409, 409]
    assert (await api.ask(str(uuid4()))).status_code == 202  # another chat is free


async def test_reusing_an_id_for_another_question_is_refused(api: Api) -> None:
    turn = await api.answer()
    assert (await api.ask(turn.chat_id, "Something else?", turn.id)).status_code == 409


async def test_trials_failure_does_not_touch_the_answer(api: Api) -> None:
    api.trials_handler = trials_down
    turn = await api.answer()
    assert (turn.bottom_line.status, turn.studies.status, turn.trials.status) == ("done", "done", "failed")

    api.trials_handler = trials_ok
    response = await api.http.post(f"/api/turns/{turn.id}/retry", json={"target": "trials"})
    assert response.status_code == 202
    retried = await api.finished(turn.id)
    assert retried.trials.status == "done"
    assert retried.bottom_line == turn.bottom_line


async def test_answer_failure_keeps_papers_and_trials_and_can_be_retried(
    api: Api, claude: FakeClaude
) -> None:
    claude.fail["write"] = ClaudeError("Claude is busy")
    turn = await api.answer()
    assert (turn.bottom_line.status, turn.bottom_line.message) == ("failed", "Claude is busy")
    assert (turn.studies.status, len(turn.studies.items), turn.trials.status) == ("done", 2, "done")

    claude.fail.clear()
    await api.http.post(f"/api/turns/{turn.id}/retry", json={"target": "answer"})
    retried = await api.finished(turn.id)
    assert retried.bottom_line.status == "done"
    assert claude.calls.count("understand") == 1  # saved work is not paid for again


async def test_unexpected_errors_are_not_shown_to_the_user(api: Api, claude: FakeClaude) -> None:
    claude.fail["understand"] = RuntimeError("secret detail")
    turn = await api.answer()
    for block in (turn.bottom_line, turn.studies, turn.trials):
        assert block.status == "failed"
        assert "secret" not in (block.message or "")


async def test_papers_that_were_not_offered_are_dropped(api: Api, claude: FakeClaude) -> None:
    claude.picks = ["999", "1", "1"]
    assert [s.pmid for s in (await api.answer()).studies.items] == ["1"]


async def test_pick_failure_falls_back_to_our_ranking(api: Api, claude: FakeClaude) -> None:
    claude.fail["pick"] = ClaudeError("busy")
    assert (await api.answer()).bottom_line.status == "done"


async def test_ranking_failure_still_shows_trials(api: Api, claude: FakeClaude) -> None:
    claude.fail["rank_trials"] = ClaudeError("busy")
    trials = (await api.answer()).trials
    assert (trials.status, trials.ranked, len(trials.items)) == ("done", False, 2)


async def test_no_matching_trials_is_a_valid_result(api: Api, claude: FakeClaude) -> None:
    claude.matches = []
    trials = (await api.answer()).trials
    assert (trials.status, trials.available) == ("empty", 2)


async def test_answer_without_citations_is_marked(api: Api, claude: FakeClaude) -> None:
    claude.cite = False
    turn = await api.answer()
    assert not turn.bottom_line.supported
    assert all(study.number is None for study in turn.studies.items)


async def test_question_outside_the_four_conditions(api: Api, claude: FakeClaude) -> None:
    claude.understanding.conditions = []
    turn = await api.answer()
    assert turn.bottom_line.status == "empty"
    assert "covers" in (turn.bottom_line.message or "")
    assert claude.calls == ["understand"]


async def test_follow_up_sees_the_earlier_answer(api: Api, claude: FakeClaude) -> None:
    first = await api.answer()
    await api.answer(first.chat_id)
    assert [t.answer_text for t in claude.seen_previous] == ["Yes, it helps."]


async def test_restart_continues_an_unfinished_answer_once(api: Api, claude: FakeClaude) -> None:
    claude.write_gate = asyncio.Event()
    turn_id = (await api.ask(str(uuid4()))).json()["id"]
    await asyncio.sleep(0.05)
    await api.jobs.close()  # the server stops mid-answer
    turn = await api.store.get_turn(turn_id)
    assert turn and turn.active

    api.jobs = api.new_jobs()
    await api.jobs.resume()
    await asyncio.sleep(0.05)
    await api.jobs.close()  # and stops again

    api.jobs = api.new_jobs()
    await api.jobs.resume()  # no third try: it fails, and the user can retry
    turn = await api.store.get_turn(turn_id)
    assert turn and not turn.active
    assert turn.bottom_line.status == "failed"


async def test_restart_finishes_the_answer(api: Api, claude: FakeClaude) -> None:
    claude.write_gate = asyncio.Event()
    turn_id = (await api.ask(str(uuid4()))).json()["id"]
    await asyncio.sleep(0.05)
    await api.jobs.close()
    claude.write_gate.set()
    api.jobs = api.new_jobs()
    await api.jobs.resume()
    assert (await api.finished(turn_id)).bottom_line.status == "done"


async def test_chat_list_shows_newest_first_and_which_are_working(api: Api, claude: FakeClaude) -> None:
    done = await api.answer()
    claude.write_gate = asyncio.Event()
    busy_chat = str(uuid4())
    await api.ask(busy_chat, "Second?")
    chats = (await api.http.get("/api/chats")).json()
    assert [(c["id"], c["active"]) for c in chats] == [(busy_chat, True), (done.chat_id, False)]


async def test_bad_requests(api: Api) -> None:
    assert (await api.http.get(f"/api/chats/{uuid4()}")).status_code == 404
    assert (await api.ask(str(uuid4()), "  ")).status_code == 422
    assert (await api.ask(str(uuid4()), "x" * 2001)).status_code == 422
    retry = await api.http.post(f"/api/turns/{uuid4()}/retry", json={"target": "answer"})
    assert retry.status_code == 404
