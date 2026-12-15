import math
from collections.abc import Sequence


def precision_at_k(ranked_ids: Sequence[str], relevant_ids: set[str], k: int) -> float:
    if k <= 0:
        raise ValueError("k must be positive")
    selected = list(ranked_ids[:k])
    return sum(item in relevant_ids for item in selected) / len(selected) if selected else 0.0


def recall_at_k(ranked_ids: Sequence[str], relevant_ids: set[str], k: int) -> float:
    if k <= 0:
        raise ValueError("k must be positive")
    return sum(item in relevant_ids for item in ranked_ids[:k]) / len(relevant_ids) if relevant_ids else 0.0


def ndcg_at_k(ranked_ids: Sequence[str], relevant_ids: set[str], k: int) -> float:
    if k <= 0:
        raise ValueError("k must be positive")
    dcg = sum(1 / math.log2(i + 2) for i, item in enumerate(ranked_ids[:k]) if item in relevant_ids)
    ideal_hits = min(k, len(relevant_ids))
    ideal = sum(1 / math.log2(i + 2) for i in range(ideal_hits))
    return dcg / ideal if ideal else 0.0
