"""
Benchmark models for Step 62.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class RetrievalBenchmarkMetrics:
    precision_at_k: float | None = None
    recall_at_k: float | None = None
    mrr: float | None = None
    ndcg: float | None = None
