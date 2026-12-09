"""Komut satırı arayüzü.

  python main.py run                # tüm akış (EDA + ön işleme + ayar + test + rapor)
  python main.py eda                # yalnızca EDA
  python main.py benchmark          # Eclat vs Apriori
  python main.py recommend "Toy Story" "Matrix, The"
Ek bayraklar: --synthetic (çevrimdışı demo verisi), --data-dir YOL
"""
import argparse
import pickle
import sys
from pathlib import Path

from src.benchmark import run_benchmark
from src.config import ROOT, SEED, EvalConfig, PreprocessConfig
from src.data import load_data
from src.eda import run_eda
from src.pipeline import run_pipeline
from src.preprocessing import prepare_dataset


def find_ids(titles, query):
    q = query.lower()
    return [i for i, t in titles.items() if q in t.lower()]


def output_dir(args):
    """Sentetik demo çıktıları ayrı klasöre gider; gerçek sonuçların üzerine yazılmaz."""
    return ROOT / "demo_output" if args.synthetic else ROOT


def cmd_recommend(args):
    path = output_dir(args) / "models" / "eclat_model.pkl"
    if not path.exists():
        sys.exit("Model bulunamadı. Önce çalıştır: python main.py run")
    with open(path, "rb") as f:
        bundle = pickle.load(f)
    model, titles = bundle["model"], bundle["titles"]
    liked = set()
    for q in args.films:
        ids = find_ids(titles, q)
        if not ids:
            print(f"'{q}' bulunamadı, atlandı.")
            continue
        print(f"'{q}' -> {titles[ids[0]]}" + (f"  (+{len(ids) - 1} eşleşme daha)" if len(ids) > 1 else ""))
        liked.add(ids[0])
    if not liked:
        sys.exit("Geçerli film yok.")
    recs = model.recommend(liked, args.top, fallback=True)
    print("\nÖneriler:")
    for i in recs:
        why = model.explain(liked, i, top=1)
        note = (f"  [güven={why[0].confidence:.2f}, lift={why[0].lift:.2f}]" if why else "  [popülerlik]")
        print(f"  {titles[i]}{note}")


def main():
    p = argparse.ArgumentParser(description="Eclat ile film öneri sistemi")
    p.add_argument("command", choices=["run", "eda", "benchmark", "recommend"])
    p.add_argument("films", nargs="*", help="recommend için film adları")
    p.add_argument("--synthetic", action="store_true", help="sentetik demo verisi kullan")
    p.add_argument("--data-dir", default=None, help="MovieLens klasörü")
    p.add_argument("--seed", type=int, default=SEED)
    p.add_argument("--top", type=int, default=10)
    args = p.parse_args()

    if args.command == "run":
        run_pipeline(args.data_dir, args.synthetic, out_dir=output_dir(args), seed=args.seed)
    elif args.command == "eda":
        ratings, movies = load_data(args.data_dir, args.synthetic)
        reports = output_dir(args) / "reports"
        run_eda(ratings, movies, PreprocessConfig().like_threshold, reports)
        print(f"EDA tamam: {reports}")
    elif args.command == "benchmark":
        ratings, movies = load_data(args.data_dir, args.synthetic)
        ds = prepare_dataset(ratings, movies, PreprocessConfig(), args.seed)
        df = run_benchmark(ds.train, (0.15, 0.10, 0.07, 0.05), EvalConfig().max_len,
                           output_dir(args) / "reports")
        print(df.to_string(index=False))
    else:
        cmd_recommend(args)


if __name__ == "__main__":
    main()
