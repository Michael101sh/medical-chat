from app.db import Database
from app.models import Article
from app.search import clean_query, merge_duplicates, search, study_type, to_study
from tests.conftest import article


def paper(pmid: str, title: str, abstract: str, year: int = 2000) -> Article:
    return Article(pmid=pmid, title=title, abstract=abstract, year=year)


def test_query_has_no_mongo_operators() -> None:
    assert clean_query('SGLT-2 AND "heart failure" -placebo (dapagliflozin)') == (
        "SGLT 2 heart failure placebo dapagliflozin"
    )


def test_study_type_uses_the_strongest_label() -> None:
    assert study_type("Journal Article|Review|Meta-Analysis") == "Meta-analysis"
    assert study_type("Journal Article") == "Journal article"


def test_updated_paper_replaces_the_old_one_in_the_same_position() -> None:
    title = "Guideline for the management of heart failure"
    merged = merge_duplicates(
        [
            paper("old", title, "First text", 2020),
            paper("other", "Other", "Else"),
            paper("new", title, "New text", 2024),
        ]
    )
    assert [a.pmid for a in merged] == ["new", "other"]


def test_short_titles_are_not_treated_as_duplicates() -> None:
    merged = merge_duplicates(
        [paper("1", "Heart failure.", "About drugs"), paper("2", "Heart failure.", "About devices")]
    )
    assert len(merged) == 2


def test_missing_abstracts_are_not_treated_as_duplicates() -> None:
    assert len(merge_duplicates([paper("1", "A", ""), paper("2", "B", "")])) == 2


async def test_search_leaves_out_retracted_papers_and_other_topics(db: Database) -> None:
    await db["articles"].insert_many(
        [
            article("1", "Temozolomide trial one"),
            article("2", "Temozolomide trial two", pub_types="Journal Article|Retracted Publication"),
            article("3", "Temozolomide trial three", comments_corrections="RetractionIn:999"),
            article("4", "Temozolomide trial four", topic="sepsis"),
        ]
    )
    assert [a.pmid for a in await search(db, ["glioblastoma"], ["temozolomide"])] == ["1"]
    assert {a.pmid for a in await search(db, ["glioblastoma", "sepsis"], ["temozolomide"])} == {"1", "4"}


async def test_strong_study_types_rank_above_case_reports(db: Database) -> None:
    await db["articles"].insert_many(
        [
            article("case", "Temozolomide in glioblastoma patients", pub_types="Case Reports"),
            article(
                "rct", "Temozolomide in glioblastoma patients today", pub_types="Randomized Controlled Trial"
            ),
        ]
    )
    assert [a.pmid for a in await search(db, ["glioblastoma"], ["temozolomide"])] == ["rct", "case"]


def test_study_shows_group_author_and_concern() -> None:
    study = to_study(
        Article(
            pmid="1",
            title="T",
            collective_name="ADVANCE Group",
            comments_corrections="ExpressionOfConcernIn:5",
        )
    )
    assert study.authors == "ADVANCE Group"
    assert study.concern
