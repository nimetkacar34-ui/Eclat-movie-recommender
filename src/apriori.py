"""Apriori (seviye bazlı). Eclat'ın doğruluğunu ve hızını karşılaştırmak için."""
from collections import Counter
from itertools import combinations

from .eclat import min_count


def apriori(transactions, min_support, max_len=None):
    """eclat() ile aynı biçimde {frozenset: sayı} döndürür."""
    n = len(transactions)
    if n == 0:
        return {}
    threshold = min_count(n, min_support)
    tx = [frozenset(t) for t in transactions]

    counts = Counter(i for t in tx for i in t)
    frequent = {frozenset([i]): c for i, c in counts.items() if c >= threshold}
    current = set(frequent)
    k = 2
    while current and (max_len is None or k <= max_len):
        candidates = set()
        for a, b in combinations(list(current), 2):
            union = a | b
            if len(union) == k and all(frozenset(s) in current
                                       for s in combinations(union, k - 1)):
                candidates.add(union)
        cnt = Counter()
        for t in tx:
            for c in candidates:
                if c <= t:
                    cnt[c] += 1
        current = {c for c, v in cnt.items() if v >= threshold}
        frequent.update({c: cnt[c] for c in current})
        k += 1
    return frequent
