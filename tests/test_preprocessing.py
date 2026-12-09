import unittest

import pandas as pd

from src.config import PreprocessConfig
from src.preprocessing import (build_baskets, clean_ratings, filter_rare_movies,
                               make_holdout, prepare_dataset, split_users)
from src.synthetic import make_synthetic


class TestCleaning(unittest.TestCase):
    def setUp(self):
        self.movies = pd.DataFrame({"movieId": [1, 2, 3], "title": ["a", "b", "c"],
                                    "genres": ["x", "y", "z"]})

    def test_clean_removes_bad_rows(self):
        r = pd.DataFrame({
            "userId":    [1, 1, 1, 2, 2, 3, 3],
            "movieId":   [1, 1, 2, 2, 99, 3, 3],
            "rating":    [3.0, 4.0, 5.0, 6.0, 4.0, None, 4.5],
            "timestamp": [1, 2, 3, 4, 5, 6, 7],
        })
        out, rep = clean_ratings(r, self.movies)
        self.assertEqual(rep["missing_dropped"], 1)
        self.assertEqual(rep["duplicates_dropped"], 1)       # (1,1): son puan (4.0) kalır
        self.assertEqual(rep["out_of_range_dropped"], 1)     # 6.0
        self.assertEqual(rep["unknown_movie_dropped"], 1)    # movieId 99
        self.assertEqual(float(out[(out.userId == 1) & (out.movieId == 1)]["rating"].iloc[0]), 4.0)
        self.assertFalse(out.duplicated(["userId", "movieId"]).any())

    def test_filter_rare_movies(self):
        r = pd.DataFrame({"userId": [1, 2, 3, 1], "movieId": [1, 1, 1, 2], "rating": [4.0] * 4})
        out = filter_rare_movies(r, 2)
        self.assertEqual(set(out.movieId), {1})


class TestBasketsAndSplits(unittest.TestCase):
    def test_binarization_threshold_and_min_likes(self):
        r = pd.DataFrame({
            "userId":  [1, 1, 1, 2, 2],
            "movieId": [1, 2, 3, 1, 2],
            "rating":  [4.0, 3.5, 5.0, 4.0, 4.5],
        })
        b = build_baskets(r, like_threshold=4.0, min_user_likes=2)
        self.assertEqual(b, {1: {1, 3}, 2: {1, 2}})
        self.assertNotIn(1, build_baskets(r, 4.0, 3))

    def test_split_disjoint_complete_reproducible(self):
        ids = list(range(100))
        a = split_users(ids, 0.7, 0.15, seed=1)
        self.assertEqual(sorted(sum(a, [])), ids)
        self.assertEqual([len(x) for x in a], [70, 15, 15])
        self.assertEqual(a, split_users(ids, 0.7, 0.15, seed=1))
        self.assertNotEqual(a, split_users(ids, 0.7, 0.15, seed=2))

    def test_holdout_partitions_basket(self):
        baskets = {1: set(range(10)), 2: set(range(5, 11))}
        for observed, hidden in make_holdout(baskets, [1, 2], 0.2, seed=0):
            self.assertTrue(hidden)
            self.assertTrue(observed)
            self.assertFalse(observed & hidden)
        out = make_holdout(baskets, [1], 0.2, seed=0)
        self.assertEqual(out[0][0] | out[0][1], baskets[1])
        self.assertEqual(len(out[0][1]), 2)


class TestPrepareDataset(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ratings, cls.movies = make_synthetic(n_users=150, n_movies=80, seed=3)
        cls.ds = prepare_dataset(cls.ratings, cls.movies, PreprocessConfig(), seed=5)

    def test_no_user_leakage_between_splits(self):
        ids = self.ds.split_ids
        self.assertFalse(set(ids["train"]) & set(ids["val"]))
        self.assertFalse(set(ids["train"]) & set(ids["test"]))
        self.assertFalse(set(ids["val"]) & set(ids["test"]))

    def test_sizes_consistent(self):
        st = self.ds.stats
        self.assertEqual(len(self.ds.train), st["n_train"])
        self.assertEqual(len(self.ds.val), st["n_val"])
        self.assertEqual(len(self.ds.test), st["n_test"])
        self.assertEqual(st["n_train"] + st["n_val"] + st["n_test"], st["n_users_kept"])

    def test_reproducible(self):
        again = prepare_dataset(self.ratings, self.movies, PreprocessConfig(), seed=5)
        self.assertEqual(again.test, self.ds.test)
        self.assertEqual(again.train, self.ds.train)


if __name__ == "__main__":
    unittest.main()
