import unittest

from src.recommend import EclatRecommender, PopularityRecommender

BASKETS = [{1, 2, 3}] * 6 + [{1, 2}] * 2 + [{4, 5}] * 2


class TestRecommenders(unittest.TestCase):
    def test_popularity_excludes_observed_and_orders(self):
        pop = PopularityRecommender().fit(BASKETS)
        self.assertEqual(pop.ranking_[:2], [1, 2])
        self.assertEqual(pop.recommend({1}, 2), [2, 3])

    def test_rules_recommend_consequent(self):
        m = EclatRecommender(0.2, 0.6, 1.0, 3).fit(BASKETS)
        recs = m.recommend({1, 2}, 3)
        self.assertEqual(recs[0], 3)
        self.assertNotIn(1, recs)
        self.assertNotIn(2, recs)

    def test_unknown_user_gets_nothing_without_fallback(self):
        m = EclatRecommender(0.2, 0.6, 1.0, 3).fit(BASKETS)
        self.assertEqual(m.recommend({99}, 3), [])
        self.assertEqual(len(m.recommend({99}, 3, fallback=True)), 3)

    def test_with_confidence_filters_without_refit(self):
        m = EclatRecommender(0.2, 0.3, 1.0, 3).fit(BASKETS)
        strict = m.with_confidence(0.9)
        self.assertLessEqual(len(strict.rules_), len(m.rules_))
        self.assertTrue(all(r.confidence >= 0.9 for r in strict.rules_))

    def test_index_and_scan_paths_agree(self):
        m = EclatRecommender(0.2, 0.3, 1.0, 3).fit(BASKETS)
        observed = {1, 2, 4}
        fast = m._scores(observed)
        slow = {}
        for ante, targets in m._index.items():
            if ante <= observed:
                for c, w in targets:
                    if c not in observed:
                        slow[c] = slow.get(c, 0) + w
        self.assertEqual({k: round(v, 9) for k, v in fast.items()},
                         {k: round(v, 9) for k, v in slow.items()})

    def test_explain_returns_triggering_rules(self):
        m = EclatRecommender(0.2, 0.6, 1.0, 3).fit(BASKETS)
        why = m.explain({1, 2}, 3)
        self.assertTrue(why)
        self.assertTrue(all(r.antecedent <= {1, 2} and r.consequent == 3 for r in why))


if __name__ == "__main__":
    unittest.main()
