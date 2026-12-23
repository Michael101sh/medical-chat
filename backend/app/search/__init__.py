"""Find candidate papers. MongoDB text search plus simple, explainable ranking. No Claude here.

One text query is not enough: the words of the condition match almost every paper in its topic and bury
the important trials. Several specific queries, merged, bring them to the top. PLAN.md has the numbers.
"""

from app.search.dedupe import merge_duplicates
from app.search.indexes import create_indexes
from app.search.query import CANDIDATES, clean_query, search
from app.search.studies import to_study
from app.search.study_types import evidence_weight, study_type

__all__ = [
    "CANDIDATES",
    "clean_query",
    "create_indexes",
    "evidence_weight",
    "merge_duplicates",
    "search",
    "study_type",
    "to_study",
]
