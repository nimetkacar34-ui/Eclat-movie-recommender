"""Çevrimdışı test/demo için MovieLens biçiminde sentetik veri üretir.

Gerçek analiz için kullanılmaz; birim testlerinin ve CI'ın internet
gerektirmeden çalışması içindir. Kullanıcıların tür tercihleri gömülüdür,
bu yüzden birliktelik kuralları gerçekten bulunabilir.
"""
import numpy as np
import pandas as pd

GENRES = ["Action", "Comedy", "Drama", "Sci-Fi", "Romance", "Thriller"]


def make_synthetic(n_users=400, n_movies=250, seed=0):
    rng = np.random.default_rng(seed)
    n_genres = len(GENRES)
    movie_ids = np.arange(1, n_movies + 1)
    movie_genre = movie_ids % n_genres
    years = rng.integers(1980, 2019, n_movies)
    movies = pd.DataFrame({
        "movieId": movie_ids,
        "title": [f"Film {i:03d} ({y})" for i, y in zip(movie_ids, years)],
        "genres": [GENRES[g] for g in movie_genre],
    })

    popularity = 1.0 / np.arange(1, n_movies + 1) ** 0.8
    rng.shuffle(popularity)

    hi = min(90, n_movies)
    lo = min(20, hi // 2)
    rows = []
    for u in range(1, n_users + 1):
        fav = rng.choice(n_genres, 2, replace=False)
        is_fav = np.isin(movie_genre, fav)
        w = popularity * np.where(is_fav, 4.0, 1.0)
        w = w / w.sum()
        chosen = rng.choice(movie_ids, int(rng.integers(lo, hi)), replace=False, p=w)
        for m in chosen:
            base = 4.3 if is_fav[m - 1] else 2.8
            r = float(np.clip(np.round(rng.normal(base, 0.7) * 2) / 2, 0.5, 5.0))
            rows.append((u, int(m), r, int(rng.integers(900_000_000, 1_600_000_000))))
    ratings = pd.DataFrame(rows, columns=["userId", "movieId", "rating", "timestamp"])
    return ratings, movies
