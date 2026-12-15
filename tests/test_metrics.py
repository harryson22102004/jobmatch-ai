import pytest

from app.metrics import ndcg_at_k, precision_at_k, recall_at_k


def test_metrics():
    ranked = ["a", "x", "b", "c"]
    relevant = {"a", "b", "c"}
    assert precision_at_k(ranked, relevant, 2) == 0.5
    assert recall_at_k(ranked, relevant, 2) == pytest.approx(2 / 3)
    assert 0 < ndcg_at_k(ranked, relevant, 3) <= 1


def test_k_must_be_positive():
    with pytest.raises(ValueError):
        precision_at_k(["a"], {"a"}, 0)
