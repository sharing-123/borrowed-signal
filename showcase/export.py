"""Collects the published tables from the analysis folder. Usage: python showcase/export.py PATH_TO_ANALYSIS"""

import json
import sys
from pathlib import Path

import pandas as pd

ROOT, SOURCE = Path(__file__).resolve().parent.parent, Path(sys.argv[1])
sys.path.insert(0, str(ROOT))
R = SOURCE / "hasil"
read = lambda name, **k: pd.read_csv(R / name, **k)
load = lambda name: json.loads((R / name).read_text(encoding="utf-8"))

COHORT = {
    "MI_48060": "mi_gse48060", "MI_60993": "mi_gse60993", "SE_57065": "septic_shock_gse57065", "ST_16561": "stroke_gse16561",
    "MI_59867": "mi_pbmc_gse59867", "MI_61144": "mi_gse61144", "CEC_66360": "mi_endothelial_gse66360",
    "MI_123342_Y1": "mi_vs_one_year_gse123342", "MI_123342": "mi_gse123342", "SE_65682_CAP": "sepsis_pneumonia_gse65682",
    "SE_65682": "sepsis_gse65682", "TR_36809_lanjut": "trauma_24_to_96h_gse36809", "TR_36809": "trauma_gse36809",
}  # fmt: skip


def english(column):
    for old, new in COHORT.items():
        if column.startswith(old + "_AUC"):
            return new + ("_adjusted" if column.endswith("sesuai") else "")
    return {"terbit": "published", "n_artikel": "articles", "kotak": "cell"}.get(column, column)


direction = read("arah_beku.csv", index_col=0).arah
for stage, name in (("internal", "development"), ("eksternal", "external")):
    t = read(f"auc_gen_{stage}.csv", index_col=0).rename(columns=english).rename_axis("gene")
    t.insert(2, "direction", direction.reindex(t.index))
    t.round(6).to_csv(ROOT / f"data/genes_{name}.csv", lineterminator="\n")

genes = read("gen_artikel.csv", dtype=str)[["pmid", "gen", "di_abstrak", "di_teks"]]
genes.columns = ["pmid", "gene", "in_abstract", "in_full_text"]
genes.to_csv(ROOT / "data/article_genes.csv", index=False, lineterminator="\n")
articles = read("artikel_epmc.csv", dtype=str).drop_duplicates("pmid").set_index("pmid")
title = read("abstrak.csv", dtype=str).drop_duplicates("pmid").set_index("pmid").judul
a = pd.DataFrame({"year": articles.pubYear, "doi": articles.doi, "title": title}).reindex(genes.pmid.unique())
a.rename_axis("pmid").to_csv(ROOT / "data/articles.csv", lineterminator="\n")
panels = read("skor_artikel_eksternal.csv").rename(columns={"n": "genes", "MI_123342": "mi", "SE_65682": "sepsis", "TR_36809": "trauma"})
panels.round(6).to_csv(ROOT / "data/panels.csv", index=False, lineterminator="\n")
check = pd.concat(read(f"sampel_putaran{r}.csv", dtype=str).assign(round=r) for r in (1, 2))
check["first_reading"] = check.iloc[:, [i for i, c in enumerate(check) if c.startswith("penilaian")][0]].map(lambda x: "correct" if x == "benar" else "wrong")
check["second_reader"] = ""
check = check.rename(columns={"gen": "gene"})[["round", "pmid", "gene", "first_reading", "second_reader"]]
check.to_csv(ROOT / "data/extraction_check.csv", index=False, lineterminator="\n")

WORDS = {
    "utama": "primary", "sesuai_sel": "leukocyte_adjusted", "kasar_tanpa_penanda_sel": "without_leukocyte_markers",
    "min_2_artikel": "at_least_2_articles", "min_3_artikel": "at_least_3_articles", "abstrak_saja": "abstract_genes",
    "koreksi_manual": "known_errors_removed", "tanpa_artikel_123342": "without_articles_using_gse123342", "AUC_lipat": "folded_auc",
    "MI_vs_pulih_1th": "mi_vs_one_year", "sepsis_CAP": "sepsis_pneumonia", "trauma_>24-96j": "trauma_24_to_96h",
}  # fmt: skip
FIELDS = {
    "terbit": "published_mean_auc", "acak": "matched_random_mean_auc", "kelebihan": "excess", "ik_kelebihan": "excess_ci95", "D": "d",
    "ik_D": "d_ci95", "acak_ik": "random_sets_range95", "p_acak": "p_random_sets",
}  # fmt: skip
out = {}
for stage, name in (("internal", "development"), ("eksternal", "external")):
    x = load(f"ringkas_{stage}.json")
    out[name] = {
        new: {"genes": x[old]["n_gen"], **{COHORT.get(k, k): {FIELDS[f]: v for f, v in d.items() if f in FIELDS} for k, d in x[old].items() if k != "n_gen"}}
        for old, new in WORDS.items()
        if old in x and isinstance(x[old], dict) and "n_gen" in x[old]
    }
    out[name]["mean_percentile"] = {COHORT.get(k, k): v for k, v in x.get("persentil_rerata", {}).items()}
k = load("ringkas_internal.json")["kandidat_spesifik"]
out["mi_specific_candidates"] = {"published": k["terbit"], "published_tested": k["n_terbit"], "unpublished": k["n_acak"], "unpublished_tested": k["n_gen_acak"]}
later, flow, rp = load("lanjut_eksternal.json"), load("alur_artikel.json"), load("panel_acak.json")
m = later["kandidat"][0]
out["mmp25_external"] = {"mi": m["MI_123342"], "mi_ci95": m["ik_MI"], "sepsis": m["SE_65682"], "trauma": m["TR_36809"]}
out["panels"] = {
    "articles": later["skor_artikel"]["n_artikel"],
    **{n: {"share_above_mi": rp[c]["terbit"], "random_share_above_mi": rp[c]["acak_median"], "random_range95": rp[c]["acak_ik"]} for n, c in (("sepsis", "SE_65682"), ("trauma", "TR_36809"))},
    "median_auc": {"mi": later["skor_artikel"]["median_AUC_infark"], "sepsis": later["skor_artikel"]["SE_65682"]["median_AUC"], "trauma": later["skor_artikel"]["TR_36809"]["median_AUC"]},
}
out["scores"] = {"all_published_genes_mi": later["skor_gabungan"]["MI_123342"]["AUC"], "neutrophil_minus_lymphocyte_mi": later["skor_neutrofil_limfosit"]["MI_123342"]["AUC"]}
out["flow"] = {"found": flow["ditemukan"], "included": flow["dipakai"], "full_text": flow["dengan teks penuh"], "pairs": flow["pasangan artikel-gen"], "unique_genes": flow["gen unik"]}
(ROOT / "results/summary.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
s = load("BEKU.json")
rows = [(f, h, "yes" if (ROOT / "frozen" / f).exists() else "no") for f, h in s["sha256"].items()]
pd.DataFrame(rows, columns=["file", "sha256", "in_repository"]).to_csv(ROOT / "frozen/hashes.csv", index=False, lineterminator="\n")
print({k: v for k, v in out.items() if k in ("flow", "panels", "scores", "mmp25_external", "mi_specific_candidates")})

# What the 3D page draws. Every bead on it is one of these rows.
x = pd.read_csv(ROOT / "data/genes_external.csv", index_col="gene")
x = x[x.published == 1].sort_values("articles", ascending=False)
lock = lambda c: x[c].where(x.direction > 0, 1 - x[c]).round(3)
g = pd.DataFrame({c: lock(n) for c, n in (("mi", "mi_gse123342"), ("sepsis", "sepsis_gse65682"), ("trauma", "trauma_gse36809"), ("adjusted", "mi_gse123342_adjusted"))})
import borrowed_signal as bs  # noqa: E402

counts = genes.gene.value_counts()
e = out["external"]
site = {
    "genes": [[n, int(x.articles[n]), *map(float, r)] for n, r in zip(g.index, g.to_numpy())],
    "leukocyte": [n for n in bs.LEUKOCYTE if n in g.index],
    "all_genes": [[n, int(c)] for n, c in counts.items()],
    "cells": x.cell.value_counts().reindex(range(100), fill_value=0).tolist(),
    "panels": panels[["mi", "sepsis", "trauma"]].round(3).to_numpy().tolist(),
    "primary": e["primary"], "adjusted": e["leukocyte_adjusted"], "before": e["without_leukocyte_markers"],
    "d": [[k, *(next(([v["d"], *v["d_ci95"]] for c, v in e[k].items() if c.startswith(w)), [None] * 3) for w in ("sepsis", "trauma"))] for k in e if k != "mean_percentile"],
    "mmp25": out["mmp25_external"], "flow": out["flow"], "share": out["panels"], "scores": out["scores"], "files": len(rows),
}  # fmt: skip
(ROOT / "docs/evidence.json").write_text(json.dumps(site, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
print(len(site["genes"]), len(site["all_genes"]), len(site["d"]), max(site["cells"]))
