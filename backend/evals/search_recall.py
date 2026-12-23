"""Do Claude's own search queries find the papers a specialist would expect?

Costs a few cents: it calls the real helper model. Run from backend/:
    python -m evals.search_recall
"""

import asyncio
import sys

from pymongo import AsyncMongoClient

from app.claude import Claude
from app.config import get_settings
from app.search import CANDIDATES, create_indexes, search

# Question, then well-known papers on it that are in our collection
CASES: list[tuple[str, dict[str, str]]] = [
    (
        "My 58-year-old patient with anemia was just diagnosed with glioblastoma. Would adding temozolomide "
        "to radiotherapy help them live longer?",
        {"15758009": "Stupp 2005", "19269895": "Stupp 2009, 5 years", "26506875": "meta-analysis 2015"},
    ),
    (
        "Should I start an SGLT2 inhibitor in my patient with reduced ejection fraction and no diabetes?",
        {"31535829": "DAPA-HF", "32865377": "EMPEROR-Reduced"},
    ),
    (
        "Do steroids help in septic shock?",
        {"29347874": "ADRENAL", "29490185": "APROCCHSS", "18184957": "CORTICUS", "12186604": "Annane 2002"},
    ),
    (
        "Which drug lowers cardiovascular risk in a type 2 diabetic with a prior heart attack?",
        {"26378978": "EMPA-REG", "27295427": "LEADER", "27633186": "SUSTAIN-6", "28605608": "CANVAS"},
    ),
    ("Is early goal-directed therapy better than usual care in septic shock?", {"24635773": "ProCESS"}),
    ("Is sacubitril/valsartan better than enalapril?", {"25176015": "PARADIGM-HF"}),
    (
        "Does tight glucose control with metformin reduce complications in overweight patients?",
        {"9742977": "UKPDS 34", "9742976": "UKPDS 33"},
    ),
]


async def main() -> None:
    settings = get_settings()
    client: AsyncMongoClient = AsyncMongoClient(settings.mongo_uri, tz_aware=True)
    db = client[settings.mongo_db]
    await create_indexes(db)
    claude = Claude(settings)
    costs: list[float] = []

    async def on_usage(usage: dict[str, object]) -> None:
        costs.append(float(str(usage["cost_usd"])))

    async def run(question: str, expected: dict[str, str]) -> tuple[int, int, str]:
        plan = await claude.understand(question, [], on_usage)
        candidates = await search(db, plan.conditions, plan.queries)
        picks = await claude.pick(plan.standalone_question, candidates, on_usage)
        position = {article.pmid: i + 1 for i, article in enumerate(candidates)}
        lines = [f"\n{question}", f"  conditions {plan.conditions}", f"  queries {plan.queries}"]
        for pmid, name in expected.items():
            place = f"position {position[pmid]}" if pmid in position else "NOT FOUND"
            lines.append(f"  {name}: {place}{', picked' if pmid in picks else ''}")
        found = sum(pmid in position for pmid in expected)
        return found, sum(pmid in picks for pmid in expected), "\n".join(lines)

    results = await asyncio.gather(*(run(question, expected) for question, expected in CASES))
    print("\n".join(text for _, _, text in results))
    total = sum(len(expected) for _, expected in CASES)
    found, picked = sum(r[0] for r in results), sum(r[1] for r in results)
    print(f"\nIn the top {CANDIDATES}: {found}/{total}. Picked: {picked}/{total}.")
    print(f"Cost ${sum(costs):.4f}")
    await claude.close()
    await client.close()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    asyncio.run(main())
