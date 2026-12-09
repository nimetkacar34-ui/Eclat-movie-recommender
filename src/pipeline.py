"""Uçtan uca akış: EDA -> ön işleme -> ayar -> eğitim -> test -> rapor."""
import pickle
from pathlib import Path

import pandas as pd

from .config import ROOT, SEED, EvalConfig, PreprocessConfig
from .data import load_data
from .eda import run_eda
from .evaluate import evaluate_model
from .preprocessing import prepare_dataset
from .recommend import EclatRecommender, PopularityRecommender
from .report import build_results_md
from .tuning import tune


def run_pipeline(data_dir=None, synthetic=False, out_dir=ROOT, seed=SEED,
                 pre_cfg=None, eval_cfg=None, do_eda=True, verbose=True):
    pre_cfg = pre_cfg or PreprocessConfig()
    eval_cfg = eval_cfg or EvalConfig()
    out_dir = Path(out_dir)
    reports, models = out_dir / "reports", out_dir / "models"
    reports.mkdir(parents=True, exist_ok=True)
    models.mkdir(parents=True, exist_ok=True)
    log = print if verbose else (lambda *a, **k: None)
    k = eval_cfg.k

    log("[1/5] Veri yükleniyor...")
    ratings, movies = load_data(data_dir, synthetic)

    if do_eda:
        log("[2/5] EDA çalışıyor (grafikler reports/figures/)...")
        run_eda(ratings, movies, pre_cfg.like_threshold, reports)

    log("[3/5] Ön işleme ve kullanıcı bazlı bölme...")
    ds = prepare_dataset(ratings, movies, pre_cfg, seed)
    st = ds.stats
    log(f"      {st['n_users_kept']} kullanıcı, {st['n_items']} film | "
        f"eğitim/doğrulama/test = {st['n_train']}/{st['n_val']}/{st['n_test']}")

    log("[4/5] Hiperparametre araması (doğrulama kümesi)...")
    tuning = tune(ds.train, ds.val, eval_cfg, st["n_items"])
    tuning.to_csv(reports / "tuning_results.csv", index=False)
    best = tuning.iloc[0]
    log(f"      en iyi: min_support={best['min_support']}, min_confidence={best['min_confidence']}")

    log("[5/5] Son model eğitimi ve test değerlendirmesi...")
    train_full = ds.train + [o | h for o, h in ds.val]       # test kullanıcıları hâlâ görülmedi
    model = EclatRecommender(float(best["min_support"]), float(best["min_confidence"]),
                             eval_cfg.min_lift, eval_cfg.max_len).fit(train_full)
    pop = PopularityRecommender().fit(train_full)
    n_items = st["n_items"]
    results = pd.DataFrame({
        "Popülerlik (baseline)": evaluate_model(lambda o, kk: pop.recommend(o, kk), ds.test, k, n_items),
        "Eclat kuralları": evaluate_model(lambda o, kk: model.recommend(o, kk), ds.test, k, n_items),
        "Eclat + popülerlik (hibrit)": evaluate_model(
            lambda o, kk: model.recommend(o, kk, fallback=True), ds.test, k, n_items),
    }).T
    results.to_csv(reports / "test_metrics.csv")

    rows = [{"antecedent": " + ".join(ds.titles.get(i, str(i)) for i in sorted(r.antecedent)),
             "consequent": ds.titles.get(r.consequent, str(r.consequent)),
             "support": r.support, "confidence": r.confidence, "lift": r.lift,
             "leverage": r.leverage, "conviction": r.conviction} for r in model.rules_[:500]]
    pd.DataFrame(rows).to_csv(reports / "rules_top500.csv", index=False)

    (reports / "results.md").write_text(
        build_results_md(ds, tuning, best, results, model, k, eval_cfg), encoding="utf-8")
    with open(models / "eclat_model.pkl", "wb") as f:
        pickle.dump({"model": model, "titles": ds.titles}, f)

    log("\nTest sonuçları:\n" + results.round(3).to_string())
    log(f"\nRapor: {reports / 'results.md'}\nModel: {models / 'eclat_model.pkl'}")
    return ds, tuning, results, model
