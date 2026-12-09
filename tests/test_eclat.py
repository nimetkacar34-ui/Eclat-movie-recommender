import math
import random
import unittest
from itertools import combinations

from src.apriori import apriori
from src.eclat import association_rules, eclat, min_count

DATA = [
    {"ekmek", "süt", "yumurta"},
    {"ekmek", "süt"},
    {"süt", "yumurta"},
    {"ekmek", "yumurta"},
    {"ekmek", "süt", "yumurta", "peynir"},
]


def brute_force(tx, min_support, max_len=None):
    n = len(tx)
    thr = min_count(n, min_support)
    items = sorted({i for t in tx for i in t})
    out = {}
    for r in range(1, (max_len or len(items)) + 1):
        for c in combinations(items, r):
            cnt = sum(set(c) <= t for t in tx)
            if cnt >= thr:
                out[frozenset(c)] = cnt
    return out


class TestFrequentItemsets(unittest.TestCase):
    def test_min_count(self):
        self.assertEqual(min_count(5, 0.4), 2)
        self.assertEqual(min_count(5, 0.41), 3)
        self.assertEqual(min_count(100, 0.0), 1)

    def test_eclat_matches_brute_force_small(self):
        for s in (0.2, 0.4, 0.6, 0.8):
            self.assertEqual(eclat(DATA, s), brute_force(DATA, s))

    def test_eclat_apriori_bruteforce_random(self):
        rng = random.Random(7)
        tx = [set(rng.sample(range(12), rng.randint(2, 7))) for _ in range(60)]
        for s in (0.05, 0.1, 0.2):
            for max_len in (None, 2, 3):
                expected = brute_force(tx, s, max_len)
                self.assertEqual(eclat(tx, s, max_len), expected)
                self.assertEqual(apriori(tx, s, max_len), expected)

    def test_empty(self):
        self.assertEqual(eclat([], 0.1), {})
        self.assertEqual(apriori([], 0.1), {})


class TestRules(unittest.TestCase):
    def test_metrics_hand_computed(self):
        # ekmek: 4/5, süt: 4/5, {ekmek,süt}: 3/5
        freq = eclat(DATA, 0.4)
        rules = association_rules(freq, len(DATA), 0.0, 0.0)
        r = next(r for r in rules if r.antecedent == frozenset({"ekmek"}) and r.consequent == "süt")
        self.assertAlmostEqual(r.support, 3 / 5)
        self.assertAlmostEqual(r.confidence, 3 / 4)
        self.assertAlmostEqual(r.lift, (3 / 4) / (4 / 5))
        self.assertAlmostEqual(r.leverage, 3 / 5 - (4 / 5) * (4 / 5))
        self.assertAlmostEqual(r.conviction, (1 - 4 / 5) / (1 - 3 / 4))

    def test_thresholds_respected(self):
        freq = eclat(DATA, 0.4)
        rules = association_rules(freq, len(DATA), 0.7, 0.9)
        self.assertTrue(rules)
        self.assertTrue(all(r.confidence >= 0.7 and r.lift >= 0.9 for r in rules))

    def test_lift_filter_drops_negative_associations(self):
        # Bu veride tüm kuralların lift'i 1'in altında (ürünler zaten çok popüler)
        freq = eclat(DATA, 0.4)
        self.assertEqual(association_rules(freq, len(DATA), 0.0, 1.0), [])

    def test_perfect_confidence_has_infinite_conviction(self):
        tx = [{"a", "b"}, {"a", "b"}, {"c"}]
        rules = association_rules(eclat(tx, 0.3), len(tx), 0.5, 0.0)
        r = next(r for r in rules if r.antecedent == frozenset({"a"}))
        self.assertTrue(math.isinf(r.conviction))


if __name__ == "__main__":
    unittest.main()
