"""What kind of study a paper is, and how much that counts."""

# PubMed labels, strongest first. The first match is the label we show.
STUDY_TYPES: tuple[tuple[str, str], ...] = (
    ("Practice Guideline", "Guideline"),
    ("Guideline", "Guideline"),
    ("Network Meta-Analysis", "Meta-analysis"),
    ("Meta-Analysis", "Meta-analysis"),
    ("Systematic Review", "Systematic review"),
    ("Randomized Controlled Trial", "Randomized trial"),
    ("Clinical Trial, Phase III", "Phase 3 trial"),
    ("Clinical Trial, Phase II", "Phase 2 trial"),
    ("Clinical Trial, Phase I", "Phase 1 trial"),
    ("Clinical Trial", "Clinical trial"),
    ("Controlled Clinical Trial", "Clinical trial"),
    ("Observational Study", "Observational study"),
    ("Case Reports", "Case report"),
    ("Review", "Review"),
)
STRONG = {"Guideline", "Meta-analysis", "Systematic review", "Randomized trial", "Phase 3 trial"}
WEAK_LABELS = {"Case Reports", "Comment", "Letter", "Editorial"}


def study_type(pub_types: str) -> str:
    labels = set(pub_types.split("|"))
    return next((shown for label, shown in STUDY_TYPES if label in labels), "Journal article")


def evidence_weight(pub_types: str) -> float:
    if WEAK_LABELS & set(pub_types.split("|")):
        return 0.5
    return 1.4 if study_type(pub_types) in STRONG else 1.0
