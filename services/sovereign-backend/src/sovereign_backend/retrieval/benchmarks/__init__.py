"""
Step 62: Retrieval Benchmarks subpackage.
"""
from sovereign_backend.retrieval.benchmarks.metrics import compute_ir_metrics
from sovereign_backend.retrieval.benchmarks.runner import run_local_search_benchmark

__all__ = ["compute_ir_metrics", "run_local_search_benchmark"]
