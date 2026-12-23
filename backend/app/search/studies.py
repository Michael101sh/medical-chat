"""How a paper is shown on the page."""

from app.models import Article, Study
from app.search.study_types import study_type


def to_study(article: Article) -> Study:
    names = [name for name in article.authors.split("|") if name]
    if len(names) > 1:
        authors = f"{names[0]} et al."
    elif names:
        authors = names[0]
    else:
        authors = article.collective_name.split("|")[0]
    return Study(
        pmid=article.pmid,
        title=article.title,
        authors=authors,
        journal=article.journal,
        year=article.year,
        study_type=study_type(article.pub_types),
        doi=article.doi or None,
        concern="ExpressionOfConcernIn" in article.comments_corrections,
    )
