"""Keşifsel veri analizi (EDA): özet istatistikler, grafikler, gözlemler."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from .utils import to_markdown  # noqa: E402


def dataset_summary(ratings, movies, like_threshold=4.0):
    per_user = ratings.groupby("userId").size()
    per_movie = ratings.groupby("movieId").size().sort_values(ascending=False)
    n = len(ratings)
    top_k = max(1, int(0.01 * len(per_movie)))
    s = {
        "n_ratings": n,
        "n_users": int(ratings["userId"].nunique()),
        "n_movies_catalog": len(movies),
        "n_movies_rated": int(ratings["movieId"].nunique()),
        "missing_values": int(ratings.isna().sum().sum()),
        "duplicate_pairs": int(ratings.duplicated(["userId", "movieId"]).sum()),
        "rating_min": float(ratings["rating"].min()),
        "rating_max": float(ratings["rating"].max()),
        "rating_mean": float(ratings["rating"].mean()),
        "rating_median": float(ratings["rating"].median()),
        "rating_std": float(ratings["rating"].std()),
        "like_ratio": float((ratings["rating"] >= like_threshold).mean()),
        "ratings_per_user_min": int(per_user.min()),
        "ratings_per_user_median": float(per_user.median()),
        "ratings_per_user_max": int(per_user.max()),
        "ratings_per_movie_median": float(per_movie.median()),
        "movies_lt5_ratings": int((per_movie < 5).sum()),
        "top1pct_share": float(per_movie.iloc[:top_k].sum() / n),
    }
    s["sparsity"] = 1 - n / (s["n_users"] * s["n_movies_rated"])
    if "timestamp" in ratings.columns:
        ts = pd.to_datetime(ratings["timestamp"], unit="s")
        s["date_start"], s["date_end"] = str(ts.min().date()), str(ts.max().date())
    liked = ratings[ratings["rating"] >= like_threshold].groupby("userId").size()
    s["basket_size_median"] = float(liked.median())
    s["basket_size_max"] = int(liked.max())
    return s


def _save(fig, path):
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def _genre_table(ratings, movies):
    merged = ratings.merge(movies[["movieId", "genres"]], on="movieId")
    merged["genre"] = merged["genres"].str.split("|")
    t = merged.explode("genre").groupby("genre")["rating"].agg(["size", "mean"])
    t.columns = ["n_ratings", "mean_rating"]
    return t.sort_values("n_ratings", ascending=False)


def make_figures(ratings, movies, like_threshold, fig_dir):
    fig_dir = Path(fig_dir)
    fig_dir.mkdir(parents=True, exist_ok=True)
    per_user = ratings.groupby("userId").size()
    per_movie = ratings.groupby("movieId").size().sort_values(ascending=False)

    fig, ax = plt.subplots(figsize=(6, 4))
    counts = ratings["rating"].value_counts().sort_index()
    ax.bar(counts.index.astype(str), counts.values, color="#4C72B0")
    ax.axvline(list(counts.index).index(like_threshold) - 0.5 if like_threshold in counts.index
               else 0, color="crimson", ls="--", label=f"beğeni eşiği ≥ {like_threshold}")
    ax.set(title="Puan dağılımı", xlabel="Puan", ylabel="Adet")
    ax.legend()
    _save(fig, fig_dir / "01_rating_distribution.png")

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    axes[0].hist(per_user, bins=40, color="#55A868")
    axes[0].set(title="Kullanıcı başına puan sayısı", xlabel="Puan sayısı", ylabel="Kullanıcı", yscale="log")
    axes[1].hist(per_movie, bins=40, color="#C44E52")
    axes[1].set(title="Film başına puan sayısı", xlabel="Puan sayısı", ylabel="Film", yscale="log")
    _save(fig, fig_dir / "02_ratings_per_user_movie.png")

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.loglog(np.arange(1, len(per_movie) + 1), per_movie.values, color="#8172B2")
    ax.set(title="Uzun kuyruk: film popülerlik sıralaması", xlabel="Film sırası (log)", ylabel="Puan sayısı (log)")
    _save(fig, fig_dir / "03_long_tail.png")

    genres = _genre_table(ratings, movies)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    axes[0].barh(genres.index[::-1], genres["n_ratings"][::-1], color="#4C72B0")
    axes[0].set(title="Türe göre puan sayısı")
    bars = axes[1].barh(genres.index[::-1], genres["mean_rating"][::-1], color="#DD8452")
    axes[1].bar_label(bars, fmt="%.2f", padding=2)
    axes[1].set(title="Türe göre ortalama puan", xlim=(0, 5))
    _save(fig, fig_dir / "04_genres.png")

    liked = ratings[ratings["rating"] >= like_threshold].groupby("userId").size()
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.hist(liked, bins=40, color="#64B5CD")
    ax.set(title=f"Sepet boyutu (puanı ≥ {like_threshold} olan film sayısı / kullanıcı)",
           xlabel="Beğenilen film sayısı", ylabel="Kullanıcı")
    _save(fig, fig_dir / "05_basket_size.png")

    top = per_movie.head(15)
    titles = movies.set_index("movieId")["title"]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh([titles.get(i, str(i))[:40] for i in top.index][::-1], top.values[::-1], color="#4C72B0")
    ax.set(title="En çok puanlanan 15 film", xlabel="Puan sayısı")
    _save(fig, fig_dir / "06_top_movies.png")

    if "timestamp" in ratings.columns:
        years = pd.to_datetime(ratings["timestamp"], unit="s").dt.year.value_counts().sort_index()
        fig, ax = plt.subplots(figsize=(7, 4))
        ax.plot(years.index, years.values, marker="o", color="#937860")
        ax.set(title="Yıllara göre puan sayısı", xlabel="Yıl", ylabel="Puan sayısı")
        _save(fig, fig_dir / "07_ratings_over_time.png")
    return genres


def observations(s):
    """Özet istatistiklerden, veriye göre değişen gözlem cümleleri üretir."""
    obs = [
        f"Matris çok seyrek: kullanıcı-film hücrelerinin %{s['sparsity'] * 100:.1f}'i boş. "
        "Seyreklik arttıkça sık kümeler yalnızca popüler filmler arasında bulunabilir; "
        "bu yüzden minimum destek eşiği düşük (yüzde birkaç) tutulur.",
    ]
    skew = ("Medyan ortalamanın üzerinde: dağılım yüksek puanlara kayık (olumlu önyargı). "
            if s["rating_median"] > s["rating_mean"] else "")
    obs.append(f"Puan ortalaması {s['rating_mean']:.2f}, medyan {s['rating_median']:.1f}. {skew}"
               "Beğeni eşiği ≥ {thr} için puanların "
               f"%{s['like_ratio'] * 100:.1f}'i 'beğeni' sayılır.")
    if s["top1pct_share"] > 0.05:
        obs.append(f"Uzun kuyruk belirgin: en popüler %1 film tüm puanların "
                   f"%{s['top1pct_share'] * 100:.1f}'ini alıyor. Popülerlik baseline'ı bu yüzden güçlü "
                   "bir rakiptir; lift gibi popülerlikten arındıran metrikler önem kazanır.")
    else:
        obs.append(f"Popülerlik yoğunlaşması düşük: en popüler %1 film puanların yalnızca "
                   f"%{s['top1pct_share'] * 100:.1f}'ini alıyor.")
    if s["movies_lt5_ratings"]:
        obs.append(f"{s['movies_lt5_ratings']} filmin 5'ten az puanı var; istatistiği güvenilmez "
                   "olduğu için ön işlemede çıkarılır.")
    obs.append(f"Kullanıcı başına puan sayısı {s['ratings_per_user_min']} ile "
               f"{s['ratings_per_user_max']} arasında (medyan {s['ratings_per_user_median']:.0f}).")
    if s["ratings_per_user_max"] > 5 * s["ratings_per_user_median"]:
        obs.append("Az sayıda çok yoğun kullanıcı var; bunlar kuralları kendi zevklerine doğru çekebilir.")
    obs.append(f"Beğeni sepetinin medyan boyutu {s['basket_size_median']:.0f}, en büyüğü "
               f"{s['basket_size_max']} film. Sepet boyutu arttıkça aday küme sayısı üstel büyür; "
               "bu yüzden sık küme uzunluğu 3 ile sınırlandı.")
    if s["missing_values"] or s["duplicate_pairs"]:
        obs.append(f"Veri kalitesi: {s['missing_values']} eksik değer, "
                   f"{s['duplicate_pairs']} tekrar eden (kullanıcı, film) çifti bulundu ve temizlenecek.")
    else:
        obs.append("Veri kalitesi: eksik değer ve tekrar eden (kullanıcı, film) çifti yok.")
    return obs


def run_eda(ratings, movies, like_threshold, reports_dir):
    reports_dir = Path(reports_dir)
    fig_dir = reports_dir / "figures"
    s = dataset_summary(ratings, movies, like_threshold)
    genres = make_figures(ratings, movies, like_threshold, fig_dir)

    per_movie = ratings.groupby("movieId").agg(n=("rating", "size"), mean=("rating", "mean"))
    titles = movies.set_index("movieId")["title"]
    top = per_movie.sort_values("n", ascending=False).head(10).reset_index()
    top["title"] = top["movieId"].map(titles)
    top = top[["title", "n", "mean"]].rename(columns={"title": "Film", "n": "Puan sayısı", "mean": "Ort. puan"})

    summary_rows = pd.DataFrame(
        [(k, f"{v:.4g}" if isinstance(v, float) else v) for k, v in s.items()],
        columns=["Metrik", "Değer"])
    gtab = genres.reset_index().rename(columns={"genre": "Tür", "n_ratings": "Puan sayısı",
                                                "mean_rating": "Ort. puan"})
    md = ["# Keşifsel Veri Analizi (EDA)", "",
          "## Veri özeti", "", to_markdown(summary_rows), "",
          "## Gözlemler", ""]
    md += [f"- {o.replace('{thr}', str(like_threshold))}" for o in observations(s)]
    md += ["", "## Grafikler", ""]
    for p in sorted(fig_dir.glob("0*.png")):
        md.append(f"![{p.stem}](figures/{p.name})")
    md += ["", "## En çok puanlanan 10 film", "", to_markdown(top), "",
           "## Türlere göre", "", to_markdown(gtab), ""]
    (reports_dir / "eda_summary.md").write_text("\n".join(md), encoding="utf-8")
    return s
