import math
import unittest

from src.evaluate import (evaluate_model, hit_rate_at_k, ndcg_at_k,
                          precision_at_k, recall_at_k)


class TestMetrics(unittest.TestCase):
    recs = [1, 2, 3, 4, 5]
    hidden = {2, 5, 9}

    def test_precision_recall_hit(self):
        self.assertAlmostEqual(precision_at_k(self.recs, self.hidden, 5), 2 / 5)
        self.assertAlmostEqual(recall_at_k(self.recs, self.hidden, 5), 2 / 3)
        self.assertEqual(hit_rate_at_k(self.recs, self.hidden, 5), 1.0)
        self.assertEqual(hit_rate_at_k(self.recs, {9}, 5), 0.0)
        self.assertAlmostEqual(precision_at_k(self.recs, self.hidden, 2), 1 / 2)

    def test_ndcg_hand_computed(self):
        dcg = 1 / math.log2(3) + 1 / math.log2(6)          # isabetler 2. ve 5. sırada
        ideal = 1 + 1 / math.log2(3) + 1 / math.log2(4)    # 3 gizli film en üstte olsaydı
        self.assertAlmostEqual(ndcg_at_k(self.recs, self.hidden, 5), dcg / ideal)

    def test_ndcg_perfect_and_zero(self):
        self.assertAlmostEqual(ndcg_at_k([9, 2, 5], {2, 5, 9}, 3), 1.0)
        self.assertEqual(ndcg_at_k([1, 3], {2}, 2), 0.0)

    def test_evaluate_model_aggregates(self):
        holdout = [({1}, {2}), ({1}, {3})]
        res = evaluate_model(lambda o, k: [2] if 1 in o else [], holdout, k=1, catalog_size=10)
        self.assertAlmostEqual(res["precision@1"], 0.5)       # 2. kullanıcı isabet etmedi
        self.assertAlmostEqual(res["hit_rate@1"], 0.5)
        self.assertAlmostEqual(res["user_coverage"], 1.0)
        self.assertAlmostEqual(res["item_coverage"], 0.1)

    def test_user_without_recs_scores_zero_and_lowers_coverage(self):
        holdout = [({1}, {2}), ({7}, {3})]
        res = evaluate_model(lambda o, k: [2] if 1 in o else [], holdout, k=1, catalog_size=10)
        self.assertAlmostEqual(res["user_coverage"], 0.5)
        self.assertAlmostEqual(res["recall@1"], 0.5)


if __name__ == "__main__":
    unittest.main()
