import pickle
import tempfile
import unittest
from pathlib import Path

from src.config import EvalConfig
from src.pipeline import run_pipeline

SMALL_GRID = EvalConfig(support_grid=(0.06, 0.10), confidence_grid=(0.4, 0.6))


class TestPipelineEndToEnd(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name)
        cls.ds, cls.tuning, cls.results, cls.model = run_pipeline(
            synthetic=True, out_dir=cls.out, eval_cfg=SMALL_GRID, verbose=False)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_outputs_exist(self):
        for rel in ("reports/eda_summary.md", "reports/results.md", "reports/tuning_results.csv",
                    "reports/test_metrics.csv", "reports/rules_top500.csv",
                    "reports/figures/01_rating_distribution.png", "models/eclat_model.pkl"):
            self.assertTrue((self.out / rel).exists(), rel)

    def test_tuning_grid_complete_and_sorted(self):
        self.assertEqual(len(self.tuning), 4)
        nd = self.tuning["ndcg@10"].tolist()
        self.assertEqual(nd, sorted(nd, reverse=True))

    def test_metrics_in_valid_range(self):
        self.assertEqual(len(self.results), 3)
        self.assertTrue(((self.results >= 0) & (self.results <= 1)).all().all())

    def test_eclat_beats_popularity_on_structured_data(self):
        # Sentetik veride tür tercihi gömülü: kişiselleştirme popülerlikten iyi olmalı
        self.assertGreater(self.results.loc["Eclat kuralları", "ndcg@10"],
                           self.results.loc["Popülerlik (baseline)", "ndcg@10"])

    def test_saved_model_loads_and_recommends(self):
        with open(self.out / "models" / "eclat_model.pkl", "rb") as f:
            bundle = pickle.load(f)
        observed, _ = self.ds.test[0]
        recs = bundle["model"].recommend(observed, 5, fallback=True)
        self.assertEqual(len(recs), 5)
        self.assertFalse(set(recs) & observed)

    def test_test_users_never_in_training(self):
        test_ids = set(self.ds.split_ids["test"])
        self.assertFalse(test_ids & (set(self.ds.split_ids["train"]) | set(self.ds.split_ids["val"])))


if __name__ == "__main__":
    unittest.main()
