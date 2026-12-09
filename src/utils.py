"""Küçük yardımcı fonksiyonlar."""


def to_markdown(df, floatfmt="{:.3f}"):
    """DataFrame'i (tabulate gerektirmeden) Markdown tablosuna çevirir."""
    cols = list(df.columns)
    lines = ["| " + " | ".join(map(str, cols)) + " |",
             "|" + "|".join("---" for _ in cols) + "|"]
    for rec in df.to_dict("records"):
        cells = [floatfmt.format(v) if isinstance(v, float) else str(v) for v in rec.values()]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)
