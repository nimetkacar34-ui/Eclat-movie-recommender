"""Sonuç raporu (reports/results.md): tablolar + otomatik metrik yorumları."""
import math

import pandas as pd

from .utils import to_markdown

METRIC_HELP = """\
| Metrik | Ne ölçer? | Nasıl okunur? |
|---|---|---|
| Destek (support) | Kuralın geçtiği kullanıcı oranı P(A ∪ B) | Düşükse kural az kişiyi kapsar, rastlantı olabilir |
| Güven (confidence) | A'yı beğenenlerin B'yi de beğenme olasılığı P(B\\|A) | Yüksek olması tek başına yetmez; B zaten popülerse güven şişer |
| Lift | Güven / P(B) | 1: bağımsız, >1: pozitif ilişki, <1: negatif ilişki. Popülerlik etkisini arındırır |
| Leverage | P(A ∪ B) − P(A)P(B) | 0'dan ne kadar büyükse beklenenin üstünde birliktelik var |
| Conviction | (1 − P(B)) / (1 − güven) | 1: bağımsız; büyüdükçe kural "yanlış çıkma" ihtimali azalır |
| Precision@k | Önerilen k filmin kaçı gizli beğenilerden | Öneri listesinin isabeti |
| Recall@k | Gizli beğenilerin kaçı ilk k içinde bulundu | Kapsama; k küçükken doğası gereği düşüktür |
| Hit rate@k | En az bir isabet alan kullanıcı oranı | "Hiç mi doğru önermedi?" sorusunun cevabı |
| NDCG@k | Sıra duyarlı kalite (üst sıradaki isabet daha değerli) | 1'e yaklaştıkça iyi |
| User coverage | Öneri alabilen kullanıcı oranı | Kural tabanlı sistemde soğuk başlangıç göstergesi |
| Item coverage | Önerilen farklı film / katalog | Düşükse sistem hep aynı popüler filmleri öneriyor |
"""


def interpret(results, rules, k):
    """Sonuçlardan otomatik, koşullu yorum cümleleri üretir."""
    pop = results.loc["Popülerlik (baseline)"]
    ecl = results.loc["Eclat kuralları"]
    hyb = results.loc["Eclat + popülerlik (hibrit)"]
    out = []
    nd = f"ndcg@{k}"
    if pop[nd] > 0:
        ratio = ecl[nd] / pop[nd]
        verb = "üstünde" if ratio > 1.05 else ("altında" if ratio < 0.95 else "yakınında")
        out.append(f"Saf Eclat kuralları NDCG@{k} bakımından popülerlik baseline'ının {verb} "
                   f"({ecl[nd]:.3f} vs {pop[nd]:.3f}, oran {ratio:.2f}).")
    if ecl["user_coverage"] < 1:
        out.append(f"Eclat'ın kullanıcı kapsaması %{ecl['user_coverage'] * 100:.1f}: kullanıcıların "
                   f"%{(1 - ecl['user_coverage']) * 100:.1f}'i için hiçbir kural tetiklenmedi (soğuk başlangıç). "
                   "Hibrit model bu kullanıcıları popülerlikle tamamlar.")
    else:
        out.append("Tüm test kullanıcıları için en az bir kural tetiklendi (kullanıcı kapsaması %100); "
                   "bu yüzden hibrit model saf Eclat ile aynı sonucu verir.")
    if abs(hyb[nd] - ecl[nd]) < 1e-12:
        pass
    elif hyb[nd] >= max(ecl[nd], pop[nd]):
        out.append(f"Hibrit model en iyi NDCG@{k} değerini verdi ({hyb[nd]:.3f}): kural ve popülerlik birbirini tamamlıyor.")
    else:
        best = "Eclat kuralları" if ecl[nd] >= pop[nd] else "popülerlik baseline'ı"
        out.append(f"Hibrit model en iyisi değil; bu veride {best} daha yüksek NDCG@{k} verdi.")
    cov_p, cov_e = pop["item_coverage"], ecl["item_coverage"]
    out.append(f"Katalog kapsaması: Eclat %{cov_e * 100:.1f}, popülerlik %{cov_p * 100:.1f}. "
               + ("Kurallar kişiselleştirme sayesinde daha çeşitli film öneriyor."
                  if cov_e > cov_p else "Kurallar da ağırlıkla popüler filmlere yoğunlaşıyor."))
    if rules:
        lifts = sorted(r.lift for r in rules)
        med = lifts[len(lifts) // 2]
        out.append(f"{len(rules)} kuralın medyan lift'i {med:.2f} (en yüksek {lifts[-1]:.2f}). "
                   "Lift > 1 olduğu için bu ilişkiler popülerlikten bağımsız bir birliktelik taşır; "
                   "ancak düşük destekli, yüksek lift'li kurallar az kişiye dayandığından temkinle yorumlanmalıdır.")
    return out


def rule_sentence(rule, titles):
    a = " + ".join(titles.get(i, str(i)) for i in sorted(rule.antecedent))
    c = titles.get(rule.consequent, str(rule.consequent))
    return (f"**{a}** beğenenlerin **{c}** beğenme olasılığı %{rule.confidence * 100:.0f}; "
            f"bu, rastgele bir kullanıcıya göre {rule.lift:.2f} kat fazla (destek %{rule.support * 100:.1f}).")


def rules_table(rules, titles, top=15):
    rows = []
    for r in rules[:top]:
        rows.append({
            "Öncül (A)": " + ".join(titles.get(i, str(i)) for i in sorted(r.antecedent)),
            "Sonuç (B)": titles.get(r.consequent, str(r.consequent)),
            "Destek": r.support, "Güven": r.confidence, "Lift": r.lift,
            "Leverage": r.leverage,
            "Conviction": r.conviction if math.isfinite(r.conviction) else float("inf"),
        })
    return pd.DataFrame(rows)


def grid_edge_notes(best, cfg):
    """En iyi değer ızgaranın kenarındaysa, ızgarayı genişletmeyi öner."""
    notes = []
    if best["min_support"] in (min(cfg.support_grid), max(cfg.support_grid)):
        notes.append("> ⚠ En iyi min_support ızgaranın kenarında; daha geniş bir aralık denenmeli "
                     "(EvalConfig.support_grid).")
    if best["min_confidence"] in (min(cfg.confidence_grid), max(cfg.confidence_grid)):
        notes.append("> ⚠ En iyi min_confidence ızgaranın kenarında; daha geniş bir aralık denenmeli "
                     "(EvalConfig.confidence_grid).")
    return notes + [""] if notes else []


def build_results_md(ds, tuning, best, results, model, k, eval_cfg):
    st = ds.stats
    md = ["# Sonuçlar ve Metrik Yorumları", "",
          "## 1. Veri hazırlama özeti", "",
          f"- Ham puan: {st['raw_rows']:,} → temizlik sonrası {st['clean_rows']:,} "
          f"(eksik: {st['missing_dropped']}, tekrar: {st['duplicates_dropped']}, "
          f"aralık dışı: {st['out_of_range_dropped']}, katalog dışı: {st['unknown_movie_dropped']})",
          f"- Seyrek film filtresi: {st['rare_movie_rows_dropped']:,} puan çıkarıldı",
          f"- Beğeni eşiği: puan ≥ {st['like_threshold']} → {st['n_users_kept']} kullanıcı, "
          f"{st['n_items']} film; sepet boyutu medyan {st['basket_size_median']}, ort. {st['basket_size_mean']:.1f}",
          f"- Kullanıcı bazlı bölme: eğitim {st['n_train']}, doğrulama {st['n_val']}, test {st['n_test']} "
          "(modelin test kullanıcılarını hiç görmediği garanti edilir)", "",
          "## 2. Hiperparametre araması (doğrulama kümesi)", "",
          f"Izgara: min_support ∈ {list(eval_cfg.support_grid)}, min_confidence ∈ {list(eval_cfg.confidence_grid)}, "
          f"max_len={eval_cfg.max_len}. Seçim ölçütü NDCG@{k}.", "",
          to_markdown(tuning.head(10)), "",
          f"**Seçilen:** min_support={best['min_support']}, min_confidence={best['min_confidence']} "
          f"({int(best['n_rules'])} kural).", "",
          *grid_edge_notes(best, eval_cfg),
          "## 3. Test sonuçları (eğitim+doğrulama ile yeniden eğitilmiş model)", "",
          to_markdown(results.reset_index().rename(columns={"index": "Model"})), "",
          "### Yorum (otomatik)", ""]
    md += [f"- {line}" for line in interpret(results, model.rules_, k)]
    md += ["", "> Not: Bu otomatik yorumların yanına kendi değerlendirmeni ekle "
           "(hangi model neden iyi/kötü, hangi eşik neden seçildi).", "",
           "## 4. En güçlü kurallar (lift'e göre)", "",
           to_markdown(rules_table(model.rules_, ds.titles)), "",
           "### Örnek kural yorumları", ""]
    md += [f"- {rule_sentence(r, ds.titles)}" for r in model.rules_[:5]]
    md += ["", "## 5. Metrik rehberi", "", METRIC_HELP]
    return "\n".join(md)
