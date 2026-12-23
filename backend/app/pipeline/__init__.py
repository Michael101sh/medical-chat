"""How one answer is built. Every step is saved to MongoDB before the page can see it.

understand -> papers: search, pick, write
           -> trials: fetch, rank
The two paths run side by side. One can fail or be slow without touching the other.
"""

from app.pipeline.assistant import Assistant
from app.pipeline.messages import NO_PAPERS, OUT_OF_SCOPE
from app.pipeline.runner import Pipeline

__all__ = ["Assistant", "NO_PAPERS", "OUT_OF_SCOPE", "Pipeline"]
