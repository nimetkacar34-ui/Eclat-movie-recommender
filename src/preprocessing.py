"""Veri temizleme, ikili (beğeni) dönüşümü ve sızıntısız veri bölme.

Akış:
  ham puanlar -> temizleme -> seyrek film filtresi -> beğeni sepetleri
  -> kullanıcı bazlı train/val/test bölme -> val/test için gizli beğeni (hold-out)

Bölme KULLANICI bazlıdır: kurallar yalnızca eğitim kullanıcılarından çıkarılır,
val/test kullanıcıları modelin hiç görmediği kişilerdir (veri sızıntısı yok).
"""
import random
from dataclasses import dataclass, field

from .config import PreprocessConfig, SEED


@dataclass
class Dataset:
    titles: dict                 # movieId -> başlık
    train: list                  # eğitim sepetleri (set listesi)
    val: list                    # [(gözlenen, gizli)]
    test: list                   # [(gözlenen, gizli)]
    split_ids: dict = field(default_factory=dict)   # {"train": [uid], ...}
    stats: dict = field(default_factory=dict)


def clean_ratings(ratings, movies):
    """Eksik, tekrar eden, aralık dışı ve kataloğda olmayan kayıtları temizler."""
    report = {"raw_rows": len(ratings)}
    r = ratings.dropna(subset=["userId", "movieId", "rating"])
    report["missing_dropped"] = len(ratings) - len(r)

    before = len(r)
    if "timestamp" in r.columns:
        r = r.sort_values("timestamp")
    r = r.drop_duplicates(["userId", "movieId"], keep="last")   # en son puan geçerli
    report["duplicates_dropped"] = before - len(r)

    before = len(r)
    r = r[r["rating"].between(0.5, 5.0)]
    report["out_of_range_dropped"] = before - len(r)

    before = len(r)
    r = r[r["movieId"].isin(movies["movieId"])]
    report["unknown_movie_dropped"] = before - len(r)

    report["clean_rows"] = len(r)
    return r.reset_index(drop=True), report


def filter_rare_movies(ratings, min_movie_ratings):
    """Çok az puanlanan filmleri çıkarır (istatistiksel olarak güvenilmez)."""
    counts = ratings.groupby("movieId")["rating"].transform("size")
    return ratings[counts >= min_movie_ratings].reset_index(drop=True)


def build_baskets(ratings, like_threshold, min_user_likes):
    """Her kullanıcı için beğendiği (puan >= eşik) filmlerin kümesi.

    Döndürür: {userId: set(movieId)}; yeterli beğenisi olmayanlar atılır.
    """
    liked = ratings[ratings["rating"] >= like_threshold]
    baskets = {}
    for uid, items in liked.groupby("userId")["movieId"]:
        s = {int(i) for i in items}
        if len(s) >= min_user_likes:
            baskets[int(uid)] = s
    return baskets


def split_users(user_ids, train_frac, val_frac, seed=SEED):
    ids = sorted(user_ids)
    random.Random(seed).shuffle(ids)
    n_train = int(len(ids) * train_frac)
    n_val = int(len(ids) * val_frac)
    return ids[:n_train], ids[n_train:n_train + n_val], ids[n_train + n_val:]


def make_holdout(baskets, users, hide_ratio, seed=SEED):
    """Her kullanıcının beğenilerinin bir kısmını gizler: (gözlenen, gizli)."""
    rng = random.Random(seed)
    out = []
    for u in sorted(users):
        items = sorted(baskets[u])
        n_hide = min(max(1, round(hide_ratio * len(items))), len(items) - 1)
        hidden = set(rng.sample(items, n_hide))
        out.append((set(items) - hidden, hidden))
    return out


def prepare_dataset(ratings, movies, cfg=None, seed=SEED):
    cfg = cfg or PreprocessConfig()
    clean, report = clean_ratings(ratings, movies)
    filtered = filter_rare_movies(clean, cfg.min_movie_ratings)
    report["rare_movie_rows_dropped"] = len(clean) - len(filtered)

    baskets = build_baskets(filtered, cfg.like_threshold, cfg.min_user_likes)
    train_ids, val_ids, test_ids = split_users(baskets, cfg.train_frac, cfg.val_frac, seed)

    sizes = sorted(len(b) for b in baskets.values())
    items = {i for b in baskets.values() for i in b}
    stats = {
        **report,
        "n_users_total": filtered["userId"].nunique(),
        "n_users_kept": len(baskets),
        "n_items": len(items),
        "like_threshold": cfg.like_threshold,
        "basket_size_median": sizes[len(sizes) // 2],
        "basket_size_mean": sum(sizes) / len(sizes),
        "n_train": len(train_ids), "n_val": len(val_ids), "n_test": len(test_ids),
    }
    titles = dict(zip(movies["movieId"].astype(int), movies["title"]))
    return Dataset(
        titles=titles,
        train=[baskets[u] for u in sorted(train_ids)],
        val=make_holdout(baskets, val_ids, cfg.hide_ratio, seed),
        test=make_holdout(baskets, test_ids, cfg.hide_ratio, seed + 1),
        split_ids={"train": sorted(train_ids), "val": sorted(val_ids), "test": sorted(test_ids)},
        stats=stats,
    )
