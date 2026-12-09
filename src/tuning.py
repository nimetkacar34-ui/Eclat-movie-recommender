"""Hiperparametre arama: min_support x min_confidence (doğrulama kümesinde)."""
import time

import pandas as pd

from .evaluate import evaluate_model
from .recommend import EclatRecommender


def tune(train, val, cfg, catalog_size):
    """Izgara arama. Seçim ölçütü: NDCG@k (eşitlikte recall@k, sonra az kural)."""
    k = cfg.k
    rows = []
    low_conf = min(cfg.confidence_grid)
    for s in cfg.support_grid:
        t0 = time.perf_counter()
        base = EclatRecommender(s, low_conf, cfg.min_lift, cfg.max_len).fit(train)
        mine_sec = time.perf_counter() - t0
        for c in cfg.confidence_grid:
            model = base.with_confidence(c)
            m = evaluate_model(lambda o, kk: model.recommend(o, kk), val, k, catalog_size)
            rows.append({"min_support": s, "min_confidence": c,
                         "n_rules": len(model.rules_), "mining_sec": round(mine_sec, 3), **m})
    df = pd.DataFrame(rows)
    df = df.sort_values([f"ndcg@{k}", f"recall@{k}", "n_rules"],
                        ascending=[False, False, True]).reset_index(drop=True)
    return df
