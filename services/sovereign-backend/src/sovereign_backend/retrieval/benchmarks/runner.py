"""
Local benchmark runner for Step 62.
"""
from __future__ import annotations

import time
from typing import Any, Callable

from sovereign_backend.retrieval.benchmarks.metrics import compute_ir_metrics


def run_local_search_benchmark(
    *,
    queries: list[dict[str, Any]],
    search_fn: Callable[[str], list[dict[str, Any]]],
    top_k: int = 10,
) -> dict[str, Any]:
    latencies: list[float] = []
    precs: list[float] = []
    recs: list[float] = []
    mrrs: list[float] = []
    ndcgs: list[float] = []

    for q in queries:
        t0 = time.perf_counter()
        results = search_fn(q["query_text"])
        latencies.append((time.perf_counter() - t0) * 1000.0)
        expected = set(q.get("relevant_source_ids") or [])
        if expected:
            m = compute_ir_metrics([r["source_id"] for r in results], expected, k=top_k)
            precs.append(m["precision_at_k"])
            recs.append(m["recall_at_k"])
            mrrs.append(m["mrr"])
            ndcgs.append(m["ndcg"])

    avg_lat = sum(latencies) / len(latencies) if latencies else 0.0
    return {
        "query_count": len(queries),
        "avg_latency_ms": avg_lat,
        "precision_at_k": sum(precs) / len(precs) if precs else None,
        "recall_at_k": sum(recs) / len(recs) if recs else None,
        "mrr": sum(mrrs) / len(mrrs) if mrrs else None,
        "ndcg": sum(ndcgs) / len(ndcgs) if ndcgs else None,
    }
