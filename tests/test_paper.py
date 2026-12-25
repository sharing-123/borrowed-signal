"""The tables, the module and the paper have to tell the same story."""

import hashlib
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import borrowed_signal as bs  # noqa: E402

PAPER = bs.summary()
COHORTS = [bs.MI, bs.SEPSIS, bs.TRAUMA]


@pytest.mark.parametrize("cohort", COHORTS)
def test_primary_estimates(cohort):
    ours, paper = bs.excess(cohort=cohort), PAPER["external"]["primary"][cohort]
    assert ours["genes"] == PAPER["external"]["primary"]["genes"] == 596
    assert ours["auc"] == pytest.approx(paper["published_mean_auc"], abs=6e-5)
    assert ours["random"] == pytest.approx(paper["matched_random_mean_auc"], abs=6e-5)
    assert ours["excess"] == pytest.approx(paper["excess"], abs=6e-5)


@pytest.mark.parametrize("cohort", COHORTS)
def test_leukocyte_adjustment(cohort):
    ours, paper = bs.excess(cohort=cohort + "_adjusted"), PAPER["external"]["leukocyte_adjusted"][cohort]
    assert ours["genes"] == PAPER["external"]["leukocyte_adjusted"]["genes"]
    assert ours["excess"] == pytest.approx(paper["excess"], abs=6e-5)


@pytest.mark.parametrize("cohort", ["mi_gse48060", "mi_gse60993", "septic_shock_gse57065", "stroke_gse16561"])
def test_development_estimates(cohort):
    ours = bs.excess(cohort=cohort, table=bs.genes("development"), scale=bs.folded)
    assert ours["excess"] == pytest.approx(PAPER["development"]["primary"][cohort]["excess"], abs=6e-5)


def test_the_criterion_is_met():
    primary = PAPER["external"]["primary"]
    assert all(primary[c]["d_ci95"][0] > bs.MARGIN for c in (bs.SEPSIS, bs.TRAUMA))
    d = bs.compare().d
    assert d["sepsis"] == pytest.approx(primary[bs.SEPSIS]["d"], abs=1.1e-4)
    assert d["trauma"] == pytest.approx(primary[bs.TRAUMA]["d"], abs=1.1e-4)


def test_panels():
    p = pd.read_csv(ROOT / "data/panels.csv")
    assert len(p) == PAPER["panels"]["articles"] == 190
    assert (p.sepsis > p.mi).mean() == pytest.approx(PAPER["panels"]["sepsis"]["share_above_mi"], abs=6e-5)
    assert (p.trauma > p.mi).mean() == pytest.approx(PAPER["panels"]["trauma"]["share_above_mi"], abs=6e-5)


def test_article_table():
    g = pd.read_csv(ROOT / "data/article_genes.csv", dtype=str)
    flow = PAPER["flow"]
    assert (len(g), g.gene.nunique(), g.pmid.nunique()) == (flow["pairs"], flow["unique_genes"], flow["included"])


def test_extraction_errors():
    c = pd.read_csv(ROOT / "data/extraction_check.csv")
    wrong = c.first_reading.eq("wrong").groupby(c["round"]).agg(["sum", "size"]).to_numpy().tolist()
    assert wrong == [[47, 336], [14, 295]]


def test_frozen_files_are_unchanged():
    listed = pd.read_csv(ROOT / "frozen/hashes.csv")
    kept = listed[listed.in_repository == "yes"]
    assert len(kept) == 9
    for row in kept.itertuples():
        assert hashlib.sha256((ROOT / "frozen" / row.file).read_bytes()).hexdigest() == row.sha256, row.file


def test_random_panels_follow_the_matched_mean():
    panel = ["S100A12", "AQP9", "MMP9", "IL1B", "TLR2"]
    drawn = bs.random_panels(panel, bs.SEPSIS)
    assert drawn.mean() == pytest.approx(bs.excess(panel, bs.SEPSIS)["random"], abs=0.01)


def test_readme_quotes_the_tables():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    p, e, a = PAPER["panels"], PAPER["external"], PAPER["external"]["leukocyte_adjusted"][bs.MI]["published_mean_auc"]
    before = e["without_leukocyte_markers"][bs.MI]["published_mean_auc"]
    quoted = [
        bs.compare(["S100A12", "AQP9", "MMP9", "IL1B", "TLR2"]).round(3).to_string(),
        f"In {p['sepsis']['share_above_mi']:.0%} the score was better for sepsis, though random panels did so in {p['sepsis']['random_share_above_mi']:.0%}",
        f"fell from {before:.2f} to {a:.2f}",
        f"an AUC of {PAPER['scores']['neutrophil_minus_lymphocyte_mi']:.2f} for infarction",
        f"the AUC of {len(bs.genes()):,} genes",
    ]
    for words in quoted:
        assert words in readme
