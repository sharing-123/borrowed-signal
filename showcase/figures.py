"""Draws the still figures of the README from the published tables, once for each GitHub theme."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import borrowed_signal as bs  # noqa: E402

PAPER = bs.summary()
SANS, SERIF = "Instrument Sans,Segoe UI,Helvetica,Arial,sans-serif", "Cormorant,Palatino Linotype,Palatino,Cambria,serif"
THEMES = {
    "dark": {"card": "#081130", "edge": "#2a3a6e", "text": "#f3ede2", "muted": "#a3aecb", "gold": "#e6bb6d", "ruby": "#ff6d86", "sapphire": "#7fa6ff", "pearl": "#c9d0e2"},
    "light": {"card": "#f8f6f1", "edge": "#d5cfc0", "text": "#0c1838", "muted": "#5a6483", "gold": "#956414", "ruby": "#b3123a", "sapphire": "#1f4fc4", "pearl": "#8a93ab"},
}  # fmt: skip
ROWS = {
    "primary": "Primary analysis", "leukocyte_adjusted": "After leukocyte adjustment", "without_leukocyte_markers": "Leukocyte markers removed",
    "at_least_2_articles": "Genes in two or more papers", "at_least_3_articles": "Genes in three or more papers", "abstract_genes": "Genes named in abstracts",
    "known_errors_removed": "Known reading errors removed", "without_articles_using_gse123342": "Papers using the test cohort removed", "folded_auc": "Direction ignored",
    "mi_vs_one_year": "Infarction against one year later", "sepsis_pneumonia": "Pneumonia sepsis only", "trauma_24_to_96h": "Trauma after 24 hours",
}  # fmt: skip


def save(name, theme, height, label, body):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" viewBox="0 0 1200 {height}" role="img" aria-label="{label}">{body}</svg>\n'
    (ROOT / "assets" / f"{name}-{theme}.svg").write_text(svg, encoding="utf8", newline="\n")


def text(x, y, words, size, fill, family=SANS, anchor="start", extra=""):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" {extra}>{words}</text>'


def card(c, height):
    corner = f'<path d="M14 54V14H54M1186 {height - 54}V{height - 14}H1146" fill="none" stroke="{c["gold"]}" stroke-width="2"/>'
    return f'<rect x="1" y="1" width="1198" height="{height - 2}" rx="4" fill="{c["card"]}" stroke="{c["edge"]}"/>' + corner


def stats(theme, c):
    flow, p = PAPER["flow"], PAPER["external"]["primary"]
    cards = [(str(flow["included"]), "papers included", "gold"), (str(flow["unique_genes"]), "published marker genes", "text")] + [
        (f"{p[k]['published_mean_auc']:.2f}", f"mean AUC in {n}", h) for k, n, h in ((bs.MI, "infarction", "ruby"), (bs.SEPSIS, "sepsis", "sapphire"), (bs.TRAUMA, "trauma", "gold"))
    ]
    body = card(c, 176)
    for i, (value, label, hue) in enumerate(cards):
        x = 120 + i * 240
        body += text(x, 96, value, 68, c[hue], SERIF, "middle", 'font-weight="500"') + text(x, 134, label, 18, c["muted"], anchor="middle")
        if i:
            body += f'<path d="M{x - 120} 46V136" stroke="{c["edge"]}"/>'
    save("stats", theme, 176, ", ".join(f"{v} {label}" for v, label, _ in cards), body)


def forest(theme, c):
    x = lambda v, left: left + (v + 0.035) / 0.125 * 370
    body, top, step = card(c, 560), 122, 32
    for left, name, hue in ((350, "Sepsis minus infarction", "sapphire"), (780, "Trauma minus infarction", "gold")):
        body += text(left, 62, name, 25, c[hue], SERIF, extra='font-weight="600"')
        body += f'<rect x="{left}" y="92" width="{x(-0.02, left) - left:.1f}" height="{step * 12 + 4}" fill="{c["ruby"]}" opacity="0.13"/>'
        body += f'<path d="M{x(-0.02, left):.1f} 92v{step * 12 + 4}" stroke="{c["ruby"]}" stroke-width="2" stroke-dasharray="5 5"/><path d="M{x(0, left):.1f} 92v{step * 12 + 4}" stroke="{c["muted"]}"/>'
        for v in (-0.02, 0, 0.02, 0.04, 0.06, 0.08):
            body += text(x(v, left), 506, f"{v:.2f}".replace("-", "−"), 14, c["muted"], anchor="middle")
    for i, (key, label) in enumerate(ROWS.items()):
        y = top + i * step
        body += text(330, y + 5, label, 16, c["text"], anchor="end", extra='font-weight="600"' if not i else "")
        for left, start, hue in ((350, "sepsis", "sapphire"), (780, "trauma", "gold")):
            row = next((v for k, v in PAPER["external"][key].items() if k.startswith(start)), None)
            if row is None:
                body += text(x(0.02, left), y + 5, "not part of this analysis", 13, c["muted"], anchor="middle")
                continue
            lo, hi = row["d_ci95"]
            body += f'<path d="M{x(lo, left):.1f} {y}H{x(hi, left):.1f}" stroke="{c[hue]}" stroke-width="{5 if not i else 2.4}" stroke-linecap="round"/>'
            m, r = x(row["d"], left), 9 if not i else 5.5
            body += f'<path d="M{m - r:.1f} {y}L{m:.1f} {y - r}L{m + r:.1f} {y}L{m:.1f} {y + r}Z" fill="{c["text"]}" stroke="{c[hue]}" stroke-width="1.5"/>'
    body += text(600, 538, "D with its 95% confidence interval. The red zone begins at the margin of −0.02, and an interval that entered it would have failed.", 15, c["muted"], anchor="middle")
    save("forest", theme, 560, "In all eleven analyses of each disease the interval for D stays above the margin of minus 0.02", body)


def lead(theme, c):
    rows = [(n, PAPER["external"]["primary"][k], h) for n, k, h in (("Infarction", bs.MI, "ruby"), ("Sepsis", bs.SEPSIS, "sapphire"), ("Trauma", bs.TRAUMA, "gold"))]
    x = lambda v: 230 + (v - 0.5) / 0.35 * 780
    body = card(c, 330)
    for v in (0.5, 0.6, 0.7, 0.8):
        body += f'<path d="M{x(v):.1f} 50V268" stroke="{c["edge"]}"/>' + text(x(v), 292, f"{v:.1f}", 15, c["muted"], anchor="middle")
    for i, (name, d, hue) in enumerate(rows):
        y, a, b = 86 + i * 70, x(d["matched_random_mean_auc"]), x(d["published_mean_auc"])
        lo, hi = (x(v) for v in d["random_sets_range95"])
        body += text(200, y + 8, name, 26, c[hue], SERIF, "end", 'font-weight="600"')
        body += f'<path d="M{lo:.1f} {y}H{hi:.1f}" stroke="{c["pearl"]}" stroke-width="14" opacity="0.35"/><path d="M{a:.1f} {y}H{b:.1f}" stroke="{c[hue]}" stroke-width="3"/>'
        body += f'<circle cx="{a:.1f}" cy="{y}" r="8" fill="{c["pearl"]}"/><path d="M{b - 11:.1f} {y}L{b:.1f} {y - 11}L{b + 11:.1f} {y}L{b:.1f} {y + 11}Z" fill="{c[hue]}"/>'
        body += text(b + 24, y + 6, f"{d['published_mean_auc']:.3f}, a lead of {d['excess']:.3f}", 17, c["text"])
    body += text(620, 316, "Mean AUC per gene. Diamonds are published genes, circles are random partners with the range of 10,000 random sets.", 14, c["muted"], anchor="middle")
    save("lead", theme, 330, "Published genes lead their random partners by 0.044 in infarction, 0.064 in sepsis and 0.081 in trauma", body)


for name, colors in THEMES.items():
    stats(name, colors)
    forest(name, colors)
    lead(name, colors)
