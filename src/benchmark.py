"""Eclat ve Apriori: sonuçların aynı olduğunu doğrular, çalışma sürelerini kıyaslar."""
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from .apriori import apriori  # noqa: E402
from .eclat import eclat  # noqa: E402


def run_benchmark(baskets, supports, max_len, reports_dir):
    reports_dir = Path(reports_dir)
    (reports_dir / "figures").mkdir(parents=True, exist_ok=True)
    rows = []
    for s in supports:
        t0 = time.perf_counter()
        e = eclat(baskets, s, max_len)
        t_e = time.perf_counter() - t0
        t0 = time.perf_counter()
        a = apriori(baskets, s, max_len)
        t_a = time.perf_counter() - t0
        if e != a:
            raise AssertionError(f"Eclat ve Apriori sonuçları farklı (min_support={s})")
        rows.append({"min_support": s, "n_itemsets": len(e),
                     "eclat_sec": round(t_e, 4), "apriori_sec": round(t_a, 4),
                     "speedup": round(t_a / t_e, 1) if t_e else float("nan")})
    df = pd.DataFrame(rows)
    df.to_csv(reports_dir / "benchmark.csv", index=False)

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(df["min_support"], df["eclat_sec"], "o-", label="Eclat (bitset)")
    ax.plot(df["min_support"], df["apriori_sec"], "s-", label="Apriori")
    ax.set(title="Çalışma süresi vs minimum destek", xlabel="min_support",
           ylabel="Saniye (log)", yscale="log")
    ax.invert_xaxis()
    ax.legend()
    fig.tight_layout()
    fig.savefig(reports_dir / "figures" / "08_runtime_eclat_vs_apriori.png", dpi=130)
    plt.close(fig)
    return df
