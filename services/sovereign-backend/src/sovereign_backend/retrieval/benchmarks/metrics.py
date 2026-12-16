"""
IR evaluation metrics for Step 62 (Precision@K, Recall@K, MRR, NDCG).
Requires labeled evaluation data; never fabricates labels.
"""
from __future__ import annotations

import math


def compute_ir_metrics(
    ranked_source_ids: list[str],
    relevant_source_ids: set[str],
    *,
    k: int = 10,
) -> dict[str, float]:
    if not relevant_source_ids:
        return {"precision_at_k": 0.0, "recall_at_k": 0.0, "mrr": 0.0, "ndcg": 0.0}
    top = ranked_source_ids[:k]
    hits = [1 if sid in relevant_source_ids else 0 for sid in top]
    prec = sum(hits) / max(1, len(top))
    rec = sum(hits) / len(relevant_source_ids)
    mrr = 0.0
    for idx, h in enumerate(hits, start=1):
        if h:
            mrr = 1.0 / idx
            break
    dcg = sum(h / math.log2(idx + 1) for idx, h in enumerate(hits, start=1))
    ideal_hits = [1] * min(len(relevant_source_ids), k)
    idcg = sum(h / math.log2(idx + 1) for idx, h in enumerate(ideal_hits, start=1))
    ndcg = dcg / idcg if idcg > 0 else 0.0
    return {"precision_at_k": prec, "recall_at_k": rec, "mrr": mrr, "ndcg": ndcg}
