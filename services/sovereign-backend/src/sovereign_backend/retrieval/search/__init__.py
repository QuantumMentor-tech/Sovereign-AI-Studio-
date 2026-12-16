"""
Step 62: Retrieval Search subpackage.
"""
from sovereign_backend.retrieval.search.hybrid import combine_hybrid_rankings
from sovereign_backend.retrieval.search.keyword import build_safe_fts_query, probe_fts5_available
from sovereign_backend.retrieval.search.vector import exact_cosine_similarity

__all__ = [
    "build_safe_fts_query",
    "combine_hybrid_rankings",
    "exact_cosine_similarity",
    "probe_fts5_available",
]
