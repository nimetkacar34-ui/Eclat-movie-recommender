"""Öneri kalitesi metrikleri (hold-out üzerinde).

Her val/test kullanıcısı için beğenilerinin bir kısmı gizlenir; model kalan
(gözlenen) beğenilerden k öneri üretir. Gizli filmleri ne kadar bulduğu ölçülür.
"""
import math


def precision_at_k(recs, hidden, k):
    return sum(r in hidden for r in recs[:k]) / k


def recall_at_k(recs, hidden, k):
    return sum(r in hidden for r in recs[:k]) / len(hidden) if hidden else 0.0


def hit_rate_at_k(recs, hidden, k):
    return float(any(r in hidden for r in recs[:k]))


def ndcg_at_k(recs, hidden, k):
    dcg = sum(1 / math.log2(i + 2) for i, r in enumerate(recs[:k]) if r in hidden)
    ideal = sum(1 / math.log2(i + 2) for i in range(min(len(hidden), k)))
    return dcg / ideal if ideal else 0.0


def evaluate_model(recommend_fn, holdout, k, catalog_size):
    """recommend_fn(gözlenen, k) -> öneri listesi. Kullanıcılar üzerinden ortalama.

    Öneri alamayan kullanıcı 0 puan alır (adil karşılaştırma); bu durum ayrıca
    `user_coverage` ile görünür kılınır.
    """
    n = len(holdout)
    sums = {"precision": 0.0, "recall": 0.0, "hit_rate": 0.0, "ndcg": 0.0}
    recommended, with_recs = set(), 0
    for observed, hidden in holdout:
        recs = recommend_fn(observed, k)
        with_recs += bool(recs)
        recommended.update(recs)
        sums["precision"] += precision_at_k(recs, hidden, k)
        sums["recall"] += recall_at_k(recs, hidden, k)
        sums["hit_rate"] += hit_rate_at_k(recs, hidden, k)
        sums["ndcg"] += ndcg_at_k(recs, hidden, k)
    out = {f"{name}@{k}": v / n for name, v in sums.items()}
    out["user_coverage"] = with_recs / n
    out["item_coverage"] = len(recommended) / catalog_size
    return out
