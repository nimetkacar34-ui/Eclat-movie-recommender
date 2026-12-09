"""Eclat algoritması (dikey veri formatı + bitset) ve birliktelik kuralları.

Her öğe için, onu içeren işlemlerin (TID) kümesi bir tamsayı bitmask'i olarak
tutulur. Bir kümenin desteği, bitmask'lerin AND (kesişim) işleminin
popcount'u ile bulunur; küme genişledikçe kesişim daralır, aday sayısı azalır.
"""
import math
from collections import defaultdict
from dataclasses import dataclass


def min_count(n_transactions, min_support):
    """Göreli minimum desteği mutlak sayıya (tavan) çevirir."""
    return max(1, math.ceil(min_support * n_transactions - 1e-9))


def eclat(transactions, min_support, max_len=None):
    """Sık öğe kümelerini bulur.

    transactions : öğe kümelerinin listesi (her biri bir işlem)
    min_support  : 0-1 arası göreli minimum destek
    max_len      : en fazla öğe kümesi uzunluğu (None = sınırsız)

    Döndürür: {frozenset(öğe kümesi): mutlak destek sayısı}
    """
    n = len(transactions)
    if n == 0:
        return {}
    threshold = min_count(n, min_support)

    masks = defaultdict(int)
    for tid, t in enumerate(transactions):
        bit = 1 << tid
        for item in t:
            masks[item] |= bit

    start = [(i, m) for i, m in masks.items() if m.bit_count() >= threshold]
    start.sort(key=lambda x: (x[1].bit_count(), x[0]))

    frequent = {}

    def recurse(prefix, items):
        for idx, (item, mask) in enumerate(items):
            itemset = prefix + (item,)
            frequent[frozenset(itemset)] = mask.bit_count()
            if max_len is not None and len(itemset) >= max_len:
                continue
            suffix = []
            for other, omask in items[idx + 1:]:
                common = mask & omask
                if common.bit_count() >= threshold:
                    suffix.append((other, common))
            if suffix:
                recurse(itemset, suffix)

    recurse((), start)
    return frequent


@dataclass(frozen=True)
class Rule:
    """A -> c kuralı (tek öğeli sonuç)."""
    antecedent: frozenset
    consequent: object
    support: float       # P(A ∪ c)
    confidence: float    # P(c | A)
    lift: float          # confidence / P(c)
    leverage: float      # P(A ∪ c) - P(A) P(c)
    conviction: float    # (1 - P(c)) / (1 - confidence)


def association_rules(frequent, n_transactions, min_confidence=0.5, min_lift=1.0):
    """Sık kümelerden tek öğeli sonuçlu kuralları üretir (lift'e göre sıralı)."""
    rules = []
    for itemset, count in frequent.items():
        if len(itemset) < 2:
            continue
        support = count / n_transactions
        for c in itemset:
            a = itemset - {c}
            conf = count / frequent[a]
            p_a = frequent[a] / n_transactions
            p_c = frequent[frozenset([c])] / n_transactions
            lift = conf / p_c
            if conf >= min_confidence and lift >= min_lift:
                conviction = math.inf if conf >= 1.0 else (1 - p_c) / (1 - conf)
                rules.append(Rule(a, c, support, conf, lift, support - p_a * p_c, conviction))
    rules.sort(key=lambda r: (-r.lift, -r.confidence, -r.support, r.consequent))
    return rules
