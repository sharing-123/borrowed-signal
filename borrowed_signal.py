"""Does a blood gene panel for myocardial infarction know about myocardial infarction?

Every function works on the two gene tables in data/, so no expression data have to be downloaded.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

__version__ = "1.0.0"
HERE = Path(__file__).resolve().parent
MI, SEPSIS, TRAUMA = "mi_gse123342", "sepsis_gse65682", "trauma_gse36809"
MARGIN = -0.02
# These genes build the leukocyte scores, so they stay out of the adjusted analysis.
LEUKOCYTE = """CSF3R FCGR3B CXCR2 CXCR1 VNN2 MNDA FPR1 TREM1 MME CD3D CD3E CD2 LCK IL7R CD27 CCR7 TCF7 CD79A MS4A1
CD14 CSF1R CD163 LILRB4 CX3CR1""".split()


def genes(stage="external"):
    """One row per gene, with its AUC in every cohort and its expression by variance cell."""
    return pd.read_csv(HERE / f"data/genes_{stage}.csv", index_col="gene")


def summary():
    """The estimates of the paper, including the bootstrap intervals."""
    return json.loads((HERE / "results/summary.json").read_text(encoding="utf-8"))


def locked(table, cohort):
    """AUC in the direction that was fixed in the development cohorts. Below 0.5 the gene moved the other way."""
    return table[cohort].where(table.direction > 0, 1 - table[cohort])


def folded(table, cohort):
    """The larger of AUC and 1 minus AUC, which ignores direction."""
    return (table[cohort] - 0.5).abs() + 0.5


def excess(panel=None, cohort=MI, table=None, scale=locked):
    """Mean AUC of a panel, mean AUC of matched random genes, and the difference.

    Matched genes come from the same cell of expression and variance and were never published as a marker.
    Without a panel, all published genes are used.
    """
    table = genes() if table is None else table
    if cohort.endswith("_adjusted"):
        table = table.drop(index=LEUKOCYTE, errors="ignore")
    auc = scale(table, cohort).dropna()
    published = table.published.loc[auc.index] == 1
    chosen = auc.index[published] if panel is None else auc.index.intersection(list(panel))
    cell = table.cell.loc[auc.index]
    pool = ~published & ~auc.index.isin(chosen)
    matched = cell.loc[chosen].map(auc[pool].groupby(cell[pool]).mean())
    kept = matched.dropna().index
    mean, random = auc.loc[kept].mean(), matched.loc[kept].mean()
    return {"genes": len(kept), "auc": mean, "random": random, "excess": mean - random}


def compare(panel=None, table=None, scale=locked):
    """The panel in infarction, sepsis and trauma. `d` is the excess in the other disease minus that in infarction."""
    table = genes() if table is None else table
    rows = pd.DataFrame({n: excess(panel, c, table, scale) for n, c in (("infarction", MI), ("sepsis", SEPSIS), ("trauma", TRAUMA))}).T
    rows["d"] = rows.excess - rows.excess["infarction"]
    rows.loc["infarction", "d"] = np.nan
    return rows.astype({"genes": int})


def random_panels(panel, cohort=MI, draws=2000, seed=1, table=None):
    """Mean AUC of `draws` random panels that match the given one, gene by gene."""
    table = genes() if table is None else table
    auc, rng = locked(table, cohort), np.random.default_rng(seed)
    chosen = table.index.intersection(list(panel))
    spare = (table.published == 0) & ~table.index.isin(chosen)
    pools = [auc[spare & (table.cell == c)].to_numpy() for c in table.cell.loc[chosen]]
    return np.mean([rng.choice(p, draws) for p in pools if len(p)], axis=0)
