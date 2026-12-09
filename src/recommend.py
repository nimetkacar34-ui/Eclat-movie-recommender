"""Modeller: Eclat kural tabanlı öneri ve popülerlik baseline'ı."""
import copy
import math
from collections import Counter, defaultdict
from itertools import combinations

from .eclat import association_rules, eclat


class PopularityRecommender:
    """Baseline: kullanıcının görmediği en çok beğenilen filmleri önerir."""

    def fit(self, baskets):
        counts = Counter(i for b in baskets for i in b)
        self.ranking_ = [i for i, _ in sorted(counts.items(), key=lambda x: (-x[1], x[0]))]
        return self

    def recommend(self, observed, k=10):
        out = []
        for i in self.ranking_:
            if i not in observed:
                out.append(i)
                if len(out) == k:
                    break
        return out


class EclatRecommender:
    """Eclat ile sık kümeler -> birliktelik kuralları -> öneri.

    Skor: kullanıcının beğenilerini öncül olarak kapsayan kuralların
    (güven x lift) toplamı. Hiç kural tetiklenmezse ve fallback=True ise
    popülerlik sıralamasıyla tamamlanır.
    """

    def __init__(self, min_support=0.06, min_confidence=0.5, min_lift=1.0, max_len=3):
        self.min_support = min_support
        self.min_confidence = min_confidence
        self.min_lift = min_lift
        self.max_len = max_len

    def fit(self, baskets):
        baskets = list(baskets)
        self.n_transactions_ = len(baskets)
        self.frequent_ = eclat(baskets, self.min_support, self.max_len)
        self.rules_ = association_rules(self.frequent_, len(baskets),
                                        self.min_confidence, self.min_lift)
        self.popularity_ = PopularityRecommender().fit(baskets)
        self._build_index()
        return self

    def _build_index(self):
        self._index = defaultdict(list)
        for r in self.rules_:
            self._index[r.antecedent].append((r.consequent, r.confidence * r.lift))
        self._max_ante = max((len(a) for a in self._index), default=0)

    def with_confidence(self, min_confidence):
        """Aynı sık kümelerle, daha yüksek güven eşiğine sahip kopya (hızlı ayar için)."""
        other = copy.copy(self)
        other.min_confidence = min_confidence
        other.rules_ = [r for r in self.rules_ if r.confidence >= min_confidence]
        other._build_index()
        return other

    def _scores(self, observed):
        scores = defaultdict(float)
        n_combos = sum(math.comb(len(observed), r) for r in range(1, self._max_ante + 1))
        if n_combos <= len(self.rules_):
            for r in range(1, self._max_ante + 1):
                for ante in combinations(sorted(observed), r):
                    for c, w in self._index.get(frozenset(ante), ()):
                        if c not in observed:
                            scores[c] += w
        else:
            for ante, targets in self._index.items():
                if ante <= observed:
                    for c, w in targets:
                        if c not in observed:
                            scores[c] += w
        return scores

    def recommend(self, observed, k=10, fallback=False):
        observed = set(observed)
        scores = self._scores(observed)
        recs = [c for c, _ in sorted(scores.items(), key=lambda x: (-x[1], x[0]))][:k]
        if fallback and len(recs) < k:
            for i in self.popularity_.recommend(observed | set(recs), k - len(recs)):
                recs.append(i)
        return recs

    def explain(self, observed, item, top=3):
        """Bir öneriyi hangi kuralların tetiklediğini döndürür."""
        observed = set(observed)
        hits = [r for r in self.rules_ if r.consequent == item and r.antecedent <= observed]
        return sorted(hits, key=lambda r: -r.confidence * r.lift)[:top]
