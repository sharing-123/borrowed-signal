"""Writes borrowed_signal.ipynb and runs it, so the saved outputs always come from the code above them."""

import sys
from pathlib import Path

import nbformat as nf
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parent.parent
REPO = "https://github.com/sharing-123/borrowed-signal"
SITE = "https://sharing-123.github.io/borrowed-signal/"
RAW = "https://raw.githubusercontent.com/sharing-123/borrowed-signal/main/assets/"
cells = []
md = lambda s: cells.append(nf.v4.new_markdown_cell(s.strip()))
code = lambda s: cells.append(nf.v4.new_code_cell(s.strip()))
clip = lambda name, alt: f'<p align="center"><img src="{RAW}{name}.webp" width="100%" alt="{alt}"></p>'

md(f"""{clip("banner", "Borrowed Signal, blood genes for infarction tested on sepsis and trauma")}

<p align="center"><a href="{SITE}">Live 3D page</a> &nbsp;·&nbsp; <a href="{REPO}">Repository</a> &nbsp;·&nbsp; <a href="{REPO}#what-this-does-not-show">Limits</a></p>

# Borrowed Signal

Many papers propose blood genes as markers of myocardial infarction. This notebook asks whether those genes know anything about infarction in particular, or whether they would greet any severe illness with the same enthusiasm.

Everything here runs on two small tables, one row per gene, with no download of expression data. In Google Colab choose Runtime and then Run all. It takes about a minute.""")
md("## The live page\n\nScroll inside the frame. In the scene with three glass columns you can point at a bead or type the name of a gene.")
code(f'from IPython.display import IFrame\n\nIFrame("{SITE}", width="100%", height=700)')
md("## 1. Fetch the tables")
code(f"""import os

if not os.path.exists("borrowed_signal.py"):
    !git clone -q --depth 1 {REPO}
    %cd -q borrowed-signal

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import borrowed_signal as bs

genes = bs.genes()
paper = bs.summary()
print(f"{{len(genes):,}} genes, of which {{genes.published.sum()}} were published as markers of infarction")""")
md("""The columns that begin with `mi`, `sepsis` and `trauma` hold the AUC of each gene in three cohorts that played no part in choosing genes or directions. `cell` says which of 100 boxes of expression and variance the gene falls in, and `direction` was fixed in two earlier infarction cohorts.""")
code("""columns = ["articles", "direction", bs.MI, bs.SEPSIS, bs.TRAUMA, "cell"]
genes[genes.published == 1].sort_values("articles", ascending=False)[columns].head(8).round(3)""")
md(f"""## 2. Why a raw AUC misleads

{clip("matching", "A tray of ruby and pearl columns, one pair for each box of expression and variance")}

Sepsis and trauma change a large part of everything the blood expresses. Pick genes at random and many of them will separate those patients from healthy people. A fair comparison therefore needs a reference, so each published gene is set against the unpublished genes in its own box.""")
code("""published = bs.compare()
published.round(4)""")
md("The last column is D, the lead over random genes in the other disease minus the lead in infarction. A clearly negative D would mean that the genes belong to infarction. The protocol set the line at −0.02 before these cohorts were opened.")
code("""INK, PANEL, PEARL, MUTED = "#050a1a", "#081130", "#f3ede2", "#a3aecb"
HUE = {"infarction": "#ff5c7a", "sepsis": "#6f9bff", "trauma": "#e6bb6d"}
COHORT = {"infarction": bs.MI, "sepsis": bs.SEPSIS, "trauma": bs.TRAUMA}
plt.rcParams.update({
    "figure.facecolor": INK, "axes.facecolor": PANEL, "savefig.facecolor": INK, "axes.edgecolor": "#2a3a6e",
    "text.color": PEARL, "axes.labelcolor": PEARL, "xtick.color": MUTED, "ytick.color": MUTED, "font.size": 11,
    "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 110,
})

rng = np.random.default_rng(0)
fig, ax = plt.subplots(figsize=(10, 5))
for i, (name, cohort) in enumerate(COHORT.items()):
    auc = bs.locked(genes, cohort)[genes.published == 1]
    ax.scatter(i + rng.normal(0, 0.085, len(auc)), auc, s=13, color=HUE[name], alpha=0.55, linewidth=0)
    row = published.loc[name]
    ax.hlines(row.random, i - 0.36, i + 0.36, color=PEARL, linewidth=2)
    ax.hlines(row.auc, i - 0.36, i + 0.36, color="#ffcf70", linewidth=3.5)
    ax.text(i + 0.38, row.auc, f"{row.auc:.3f}", va="center", color="#ffcf70")
ax.axhline(0.5, color=MUTED, linewidth=0.8, linestyle="--")
ax.set_xticks(range(3), COHORT, fontsize=13)
ax.set(ylabel="AUC, direction fixed in advance", xlim=(-0.6, 2.75))
ax.set_title("596 published genes in three diseases. Gold is their mean, white is their random partners.", loc="left", fontsize=11)
plt.show()""")
md("## 3. Could the lead be luck?\n\nDraw 10,000 random gene sets that match the published ones box by box, and see how often one of them does as well.")
code("""marked = genes.index[genes.published == 1]
fig, axes = plt.subplots(1, 3, figsize=(12, 3.2), sharey=True)
for ax, (name, cohort) in zip(axes, COHORT.items()):
    drawn = bs.random_panels(marked, cohort, draws=10_000)
    real = published.auc[name]
    ax.hist(drawn, bins=45, color=MUTED, alpha=0.75)
    ax.axvline(real, color=HUE[name], linewidth=3)
    ax.set_title(f"{name}, {np.sum(drawn >= real)} of 10,000 sets as good", fontsize=10.5, loc="left")
    ax.set_xlabel("mean AUC")
axes[0].set_ylabel("random gene sets")
plt.tight_layout()
plt.show()""")
md("The published genes do carry a signal of their own. The question is whose signal it is.")
md(f"""## 4. The margin

{clip("margin", "Gold and sapphire rods in front of a red glass gate")}

The intervals below come from 1,000 bootstrap samples of patients and papers. They need the expression data, so they are read from the results file and not recomputed here.""")
code("""rows = []
for name, analysis in paper["external"].items():
    if name == "mean_percentile":
        continue
    for cohort, v in analysis.items():
        if isinstance(v, dict) and "d" in v:
            low, high = v["d_ci95"]
            rows.append((name.replace("_", " "), cohort.split("_")[0], v["d"], low, high, low > bs.MARGIN))
table = pd.DataFrame(rows, columns=["analysis", "disease", "D", "low", "high", "above the margin"])
print(f"{table['above the margin'].sum()} of {len(table)} intervals stay above {bs.MARGIN}")
table""")
md("## 5. Take away the white cells\n\nNeutrophils often rise and lymphocytes often fall in severe illness. After adjustment for neutrophil, lymphocyte and monocyte scores, this is what remains.")
code("""rows = {}
for name, cohort in COHORT.items():
    before = bs.excess(cohort=cohort, table=genes.drop(index=bs.LEUKOCYTE, errors="ignore"))
    after = bs.excess(cohort=cohort + "_adjusted")
    rows[name] = {"AUC before": before["auc"], "AUC after": after["auc"], "lead before": before["excess"], "lead after": after["excess"]}
pd.DataFrame(rows).T.round(3)""")
md("In infarction the average gene falls almost to 0.5, which is chance. The scores are built from expression themselves and may absorb some activation of the cells, so this does not prove that cell counts explain everything.")
md("## 6. Whole panels\n\nReaders rarely use one gene. Here is the combined score of every paper that proposed at least three measurable genes. A dot above the diagonal is a panel that recognised the other disease better.")
code("""panels = pd.read_csv("data/panels.csv")
fig, axes = plt.subplots(1, 2, figsize=(10, 4.9))
for ax, name in zip(axes, ("sepsis", "trauma")):
    above = panels[name] > panels.mi
    ax.scatter(panels.mi, panels[name], s=26, c=np.where(above, HUE[name], HUE["infarction"]), alpha=0.75, linewidth=0)
    ax.plot([0.3, 1], [0.3, 1], color="#e6bb6d", linewidth=1)
    chance = paper["panels"][name]["random_share_above_mi"]
    ax.set(xlabel="AUC in infarction", ylabel=f"AUC in {name}", xlim=(0.3, 1.01), ylim=(0.3, 1.01), aspect="equal")
    ax.set_title(f"{above.mean():.0%} above the line, random panels {chance:.0%}", fontsize=11, loc="left")
plt.tight_layout()
plt.show()""")
md("For sepsis the random panels do nearly the same, so this result alone says little about published genes. It is a reminder of why the random reference matters.")
md("## 7. Is any gene particular to infarction?\n\nThe rule was an AUC of at least 0.70 in both early infarction cohorts, in the same direction, and below 0.60 in septic shock and stroke.")
code("""early = bs.genes("development")
faithful = (
    (bs.locked(early, "mi_gse48060") >= 0.70)
    & (bs.locked(early, "mi_gse60993") >= 0.70)
    & (bs.folded(early, "septic_shock_gse57065") < 0.60)
    & (bs.folded(early, "stroke_gse16561") < 0.60)
)
known = early.published == 1
print(f"{(faithful & known).sum()} of {known.sum()} published genes and {(faithful & ~known).sum()} of {(~known).sum():,} others")
for gene in early.index[faithful & known]:
    print(gene, {n: round(float(bs.locked(genes, c)[gene]), 2) for n, c in COHORT.items()})""")
md("It met new patients and preferred sepsis, and preferred trauma even more.")
md("""## 8. Try your own genes

Put any gene symbols in the list and run the cell. Genes that were not measured in all three cohorts are left out, and `genes` in the answer tells you how many remained.""")
code("""mine = ["S100A12", "AQP9", "MMP9", "IL1B", "TLR2"]

result = bs.compare(mine)
drawn = {name: bs.random_panels(mine, cohort) for name, cohort in COHORT.items()}
result["better than random"] = [f"{np.mean(drawn[n] < result.auc[n]):.0%}" for n in result.index]
result.round(3)""")
md("A positive D means that the list has a larger lead in that disease than in infarction. This is a description of three cohorts and not a test for use in patients.")
md("## 9. The seal\n\nProtocol, code, gene list and directions were hashed before the last three cohorts were analysed. The files are kept byte for byte, so you can check them.")
code("""import hashlib
from pathlib import Path

listed = pd.read_csv("frozen/hashes.csv")
kept = listed[listed.in_repository == "yes"].copy()
kept["unchanged"] = [hashlib.sha256(Path("frozen", f).read_bytes()).hexdigest() == h for f, h in zip(kept.file, kept.sha256)]
kept.assign(sha256=kept.sha256.str[:16] + "…")[["file", "sha256", "unchanged"]]""")
md(f"""## 10. What to keep in mind

No cohort held patients with chest pain who turned out not to have an infarction, and they are the people a test is for. The infarction controls had stable coronary disease while the other controls were healthy, which favours sepsis and trauma in raw numbers. The gene list was read from papers by a program, and a check of 295 pairs found 4.7% that were wrong. The study was not preregistered.

The [repository]({REPO}#readme) explains the design in full.""")

for i, cell in enumerate(cells):
    cell["id"] = f"cell-{i:02d}"
nb = nf.v4.new_notebook(cells=cells, metadata={"colab": {"provenance": [], "toc_visible": True}, "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}})
NotebookClient(nb, timeout=120, record_timing=False, resources={"metadata": {"path": str(ROOT)}}).execute()
nb.metadata["language_info"] = {"name": "python"}
nf.validate(nb)
out = nf.writes(nb) + "\n"
if str(ROOT).lower().replace("\\", "/") in out.lower().replace("\\\\", "/"):
    sys.exit("an output contains a local path")
(ROOT / "borrowed_signal.ipynb").write_text(out, encoding="utf-8", newline="\n")
for c in cells:
    for o in c.get("outputs", []):
        print(">>", "".join(o.get("text", "") or o.get("data", {}).get("text/plain", "")).strip()[:1500])
