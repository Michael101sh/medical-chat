# Plan: clinical answer chat

Status: **approved**. Decisions are in section 11.

## 1. What we are building

A chat page like Claude's. The clinician's messages are on the right and the answers on the left, with the chat history in a sidebar. Every answer has three blocks, always in this order:

1. **Bottom line**: 3 to 5 plain sentences, with the main finding first.
2. **Studies**: the papers the bottom line cites.
3. **Clinical trials**: recruiting trials, from the trials service.

**The main idea: MongoDB holds the truth and the page only displays it.** The backend builds the answer as a background job and saves each piece before sending it. Leaving, refreshing, switching tabs and coming back tomorrow then all work the same way: load what is saved.

## 2. Your requirements

| You asked for | How it works |
|---|---|
| REST only, no WebSocket | Questions are sent with POST, which returns at once. TanStack Query polls each open chat while its answer is being built, then stops |
| One general user | A fixed `user_id: "default"` on every chat, so real users can be added later |
| Tabs inside the page, chat history | A tab bar above the chat. "+" opens a new chat, and a chat in the sidebar opens as a tab. Closing a tab keeps the chat in history. Open tabs are remembered in localStorage, and the active chat is in the URL |
| Save before the answer returns | Every update is written to Mongo first. The page only ever reads saved data |
| Draft in localStorage | One draft per chat, plus one for a new chat. Cleared only after the server accepts the question |
| TanStack Query | It holds all server data: sending, polling, caching and errors |
| Distinct bottom line | A highlighted card with larger text. Studies and trials are quieter lists with their own headings |
| Unreliable trials service | See section 5 |

## 3. How an answer is built

```
POST question -> save turn -> return at once
                    |
                    +-- understand: which condition, 3-5 search queries, patient details
                    |      |
                    |      +-- papers: search -> pick up to 10 -> write bottom line (streams)
                    |      +-- trials: cache or service -> rank against the question
                    |
        each step: save to Mongo; the page polls GET /api/chats/{id}
```

The trials path runs separately, so it never delays the papers path, and a failure in one does not touch the other.

- **Understand** (Claude, structured output). Accepts one or more of the four conditions, so heart failure with type 2 diabetes works: we search both topics and merge both trial lists. Also catches questions outside the four conditions, and turns a follow-up into a full question using the earlier questions and bottom lines.
- **Search** (Mongo text index, no Claude). Run each query, raise stronger study types, remove retracted papers, collapse duplicate papers (some guidelines appear two or three times), merge into about 60 candidates.
- **Pick** (Claude, structured output). Reads only title, year and study type. We drop any PMID that was not in the list.
- **Bottom line** (Claude, streamed, with citations). Reads only the picked abstracts. Citations come from the API and point to the exact passage, so Claude cannot invent a reference. If the abstracts do not cover a patient detail, such as the anemia, the answer says so.
- **If nothing is cited**, the bottom line is labelled as not supported by the studies, and the papers appear as "Reviewed, not cited". If the bottom line fails, the picked papers still show, with a Retry button.

This is "a Claude agent in the loop" with fixed steps, not free-running. It is easier to test, and its cost and time are predictable.

### Why search needs this many steps

I tested search on the real data with four questions and well-known papers for each. The figure is the position of the papers in the results.

| Method | Temozolomide (key 2005 trial) | Worst position across the four questions |
|---|---|---|
| Clinician's question as typed | 42 | one paper not in the top 200 |
| One keyword query | 41 | 165 |
| Several drug-specific queries, merged, with study type | **2** | **48** |

So plain search would miss key papers, and about 60 candidates is a sensible number. I wrote the test queries by hand, so Claude's own queries were tested later: section 9 has the result. In three extra questions, four of five known papers were in the top 20. The fifth came 111th: it is about early sepsis care protocols, and I had wrongly searched for it with fluid-type queries.

## 4. Data and API

**`chats`**: `_id` (UUID), `user_id`, `title`, `created_at`, `updated_at`

**`turns`**: one document per question *and* its answer, so there is never a question without an answer record.

```
_id, chat_id, question, created_at, active, runs, usage
understanding: { conditions, standalone_question, queries }
bottom_line:   { status, stage, segments: [{ text, citations }], supported, message }
studies:       { status, items: [paper snapshot], message }
trials:        { status, items: [trial + why it fits], available, ranked, fetched_at, stale, attempt, message }
```

- `status` is `running`, `done`, `empty` or `failed`.
- `active` means a job is working on the turn. The page polls while it is true. A unique index allows only one active turn per chat, even if two requests arrive together.
- `runs` counts restarts, so a broken turn is not resumed forever.
- Each block is updated with `$set` on its own fields, so the two paths cannot overwrite each other.

**`trials_cache`**: one document per condition, with `fetched_at`.

**Indexes**, created at backend startup so a database reset is safe: text on title, MeSH terms and abstract; unique `pmid`; `turns(chat_id, created_at)`; `chats(user_id, updated_at)`.

| Endpoint | Purpose |
|---|---|
| `GET /api/chats` | Sidebar list |
| `GET /api/chats/{id}` | A chat with its turns. The page polls this |
| `POST /api/chats/{id}/turns` | Ask. The browser creates the IDs, so a double click or a retry cannot pay twice |
| `POST /api/turns/{id}/retry` | Retry one failed block |

## 5. Trials

The service answers in 4 to 15 seconds. About 25% of calls fail, and 10% hang for 90 seconds.

- **Timeout:** 20 seconds per attempt. Shorter would throw away good answers.
- **Retries:** up to 4 attempts with short waits. If failures are independent, about 1 or 2 lookups in 100 still fail. The worst case is over 80 seconds, so the block shows "Still trying, attempt 2 of 4".
- **Cache:** 24 hours in Mongo, filled at startup. Tabs asking at the same time share one request.
- **If refresh fails:** show the older list with its date. With no older list, show an error and a Retry button in this block only.
- **Relevance:** the service returns the same 30 trials for any question, many of them general registries. Claude ranks them and says why each fits. "No close match" is a valid result. If ranking fails, show the plain list, labelled as not ranked.

## 6. The page

- All three slots appear at once in their final order, so nothing jumps when trials arrive first.
- While waiting, show the real stage: "Searching 10,000 papers", then "Reading 10 papers".
- Chosen papers appear before the bottom line is finished. At the end, cited ones are numbered and the rest are folded under "Also reviewed".
- Citation numbers jump to the study and show the quoted passage.
- Returning later shows the saved answer with its date, and a way to refresh trials.
- A new question scrolls to the top, so the bottom line stays in view while the answer grows. Enter sends, Shift+Enter adds a line.
- Built with Tailwind CSS and the frontend-design skill.
- No state management package. TanStack Query holds the server data, the URL holds the open chat, and small hooks with localStorage hold tabs and drafts. Checked again after the page was built: nothing needs one.
- A small note appears if the backend cannot be reached. The last loaded answer stays on screen and polling keeps trying.

## 7. Added beyond your list

- **Jobs survive leaving the page.** They belong to the server, not to the connection.
- **Backend restart during an answer.** Unfinished blocks resume once at startup, then fail with a Retry button instead of loading forever.
- **Questions we cannot answer:** outside the four conditions, or no good evidence. Each gets a clear message.
- **Claude problems:** refused, cut off or rate limited. Each is handled per block.
- **One answer at a time per chat.** Other chats can run in parallel.
- **Safety note:** the answer summarises studies and does not replace clinical judgement.

**Left out on purpose:** login, WebSocket push (polling saved data is simpler and enough here), several backend workers (jobs run inside one process), renaming and deleting chats, vector search.

**Error tracking, for now with `console.log`.** One small `trackError` function in the page receives every error: failed requests, polling errors, a block that failed, and page crashes. Each entry has the error, where it happened, and the chat and turn IDs, but not the question text, because it can hold patient details. A real tracking service can later replace the inside of that one function.

## 8. Build order

Part by part. Each part ends with a review and its own commit, and nothing is committed without your permission.

| Part | What | Status |
|---|---|---|
| 1 | Settings, data models, storage | Done |
| 2 | Paper search and the Claude steps | Done |
| 3 | Trials: timeout, retries, cache | Done |
| 4 | Answer pipeline, background jobs, REST API | Done |
| 5 | Backend unit tests and search check | Done |
| 6 | Page basics: Tailwind, API client, polling, error tracking | Done |
| 7 | One answer: the three blocks and their states | Done |
| 8 | Chat: messages, text box, drafts | Done |
| 9 | Tabs and chat history | Done |
| 10 | Checks in the browser, and fixes | Done |
| 11 | *If time permits:* filters by year and study type | |

Frontend unit tests are written in the same part as the code they test.

### Code layout

One folder per area and one job per file, in the backend and the frontend.

**Backend** (`backend/app`)

| Where | What is in it |
|---|---|
| `main.py`, `config.py` | Startup and settings |
| `api/` | Routes (chats, turns, health), request bodies, dependencies |
| `models/` | The answer blocks, chat and turn, paper |
| `db/` | Reading and writing chats and turns |
| `search/` | Indexes, queries, ranking by study type, duplicates |
| `claude/` | Calls, prompts, reply shapes, citations, cost |
| `trials/` | One request, retries and sharing, cache |
| `pipeline/`, `jobs.py` | The papers path, the trials path, background jobs |

**Frontend** (`frontend/src`, built in parts 6 to 9)

| Where | What is in it |
|---|---|
| `main.tsx`, `App.tsx` | Startup and the page layout |
| `api/` | Request functions, response types, TanStack Query hooks |
| `features/answer/` | One component per block: bottom line, studies, trials |
| `features/chat/` | Message list, question, text box, drafts |
| `features/tabs/` | Tab bar and chat history |
| `lib/` | Error tracking and localStorage |
| `components/` | Parts shared across the page: header, connection note, crash screen |

One component per file, with its test next to it.

## 9. How we check it

### Running the checks

In `backend`: `pip install -r requirements-dev.txt`, then `python -m pytest`, `ruff check app tests evals` and `mypy`. In `frontend`: `npm test`, `npm run lint` and `npm run build`.

### Unit tests

Fast, free and repeatable. Claude and the trials service are replaced by fakes, so no test calls a real one.

**Backend** (pytest, with a temporary MongoDB database per test). Run in `backend`: `python -m pytest`

| Area | What is tested |
|---|---|
| Search | Special characters removed from queries. Retracted papers and other topics left out. Reprints merged, but different papers with the same short title kept. Strong study types ranked higher |
| Trials | Retry after errors, giving up on a hang, cache, old list when the service is down, one shared request, only recruiting trials, broken replies |
| Citations | Papers numbered in the order they are first cited |
| Answers | Question saved before the answer. Partial text readable. Same question sent twice runs once. One answer at a time per chat |
| Failures | A trials failure leaves the answer alone, and the reverse. Retry of one block. Internal error details never shown. Papers we did not offer are dropped |
| Restart | An unfinished answer continues once, then fails with a retry |

**Frontend** (Vitest and Testing Library)

| Area | What is tested |
|---|---|
| Polling | Runs while an answer is being built, and stops when it is done |
| Drafts | One per chat, survives a reload, cleared only after the server accepts the question |
| Tabs | Open, close, remember after a reload, a new chat for each "+" |
| Answer blocks | Each state: loading, done, empty, failed, old trials, no citations |
| Citations | A number shows its quote and leads to the right study |
| Text box | Enter sends, Shift+Enter adds a line, no sending while an answer is running |
| Error tracking | Errors reach `trackError`, without the question text |

### Checks with the real services

- **Search with Claude's own queries** (`python -m evals.search_recall`, about half a cent): 16 of 17 well-known papers were among the 60 candidates, and Claude picked 14. The missing one is CANVAS. Claude's queries named other drugs of the same class.
- **Numbers:** in four real answers, every figure appears in an abstract Claude was given.
- **Crash:** the backend was killed mid-answer and restarted, with the trials service unreachable. The answer finished, and only the trials block failed.

**By hand in the browser**

| Check | Result |
|---|---|
| Reload mid-answer and return | The half-written answer is there and finishes |
| Two answers running at the same time | Both finish, and history marks them as working |
| A follow-up question | Rewritten with the earlier patient details |
| Citations, new chats, phone width | Work |
| Stop or restart the backend mid-answer | Not done in the browser. The restart was checked against the API (above), and tests cover the page's recovery |
| Trials failing while the bottom line works | Checked against the API (above) and in tests |
| Answers for all four conditions against their abstracts | Numbers checked on four answers. A clinical reading of them is still worth doing |

## 10. Models and cost

| Step | Suggested model |
|---|---|
| Understand, pick, rank trials | Haiku 5.5: small, fast tasks |
| Bottom line | Opus 5.6: the part the clinician relies on |

Measured on four real questions: $0.055 to $0.069 each. Token use and cost are saved on every turn.

Opus 5.6 requires 30-day data retention by Anthropic. That is fine for this assessment, but matters for real patient data.

## 11. Decisions made

1. **Tabs** are inside the page, not browser tabs.
2. **Models**: Haiku 5.5 for the small steps, Opus 5.6 for the bottom line.
3. **Transport**: REST with polling. No WebSocket.
