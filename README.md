<p align="center"><a href="https://sharing-123.github.io/borrowed-signal/"><img src="assets/banner.webp" width="100%" alt="Borrowed Signal, blood genes for infarction tested on sepsis and trauma"></a></p>

<h1 align="center">Borrowed Signal</h1>

<p align="center"><em>The blood knew that something was wrong. It never said it was the heart.</em></p>

<p align="center">
  <a href="https://sharing-123.github.io/borrowed-signal/"><img src="https://img.shields.io/badge/Live-3D_page-e6bb6d?style=for-the-badge&labelColor=081130" alt="Live 3D page"></a>
  <a href="https://colab.research.google.com/github/sharing-123/borrowed-signal/blob/main/borrowed_signal.ipynb"><img src="https://img.shields.io/badge/Open_in-Colab-e6bb6d?style=for-the-badge&labelColor=081130&logo=googlecolab&logoColor=e6bb6d" alt="Open the notebook in Colab"></a>
  <a href="https://github.com/sharing-123/borrowed-signal/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/sharing-123/borrowed-signal/ci.yml?style=for-the-badge&label=Numbers_checked&labelColor=081130&color=1f4fc4" alt="Tests"></a>
  <a href="data"><img src="https://img.shields.io/badge/Genes-739_from_267_papers-b3123a?style=for-the-badge&labelColor=081130" alt="739 genes from 267 papers"></a>
  <a href="https://osf.io/db6p9"><img src="https://img.shields.io/badge/Record-OSF_db6p9-1f4fc4?style=for-the-badge&labelColor=081130" alt="Retrospective record on OSF"></a>
  <a href="https://pypi.org/project/borrowed-signal/"><img src="https://img.shields.io/pypi/v/borrowed-signal?style=for-the-badge&label=PyPI&labelColor=081130&color=1f4fc4" alt="Version on PyPI"></a>
  <a href="https://doi.org/10.5281/zenodo.25681389"><img src="https://img.shields.io/badge/DOI-10.5281/zenodo.25681389-1f4fc4?style=for-the-badge&labelColor=081130" alt="DOI 10.5281/zenodo.25681389"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-1f4fc4?style=for-the-badge&labelColor=081130" alt="MIT licence"></a>
</p>

<p align="center">Lies Dina Liastuti <a href="https://orcid.org/0000-0002-0489-3665"><img src="https://img.shields.io/badge/ORCID-0000--0002--0489--3665-a6ce39?logo=orcid&logoColor=white" alt="ORCID 0000-0002-0489-3665"></a><br>Muhammad Allam Rafi <a href="https://orcid.org/0009-0000-3771-4486"><img src="https://img.shields.io/badge/ORCID-0009--0000--3771--4486-a6ce39?logo=orcid&logoColor=white" alt="ORCID 0009-0000-3771-4486"></a><br>Averina Geffanie Suwana <a href="https://orcid.org/0000-0002-8514-7196"><img src="https://img.shields.io/badge/ORCID-0000--0002--8514--7196-a6ce39?logo=orcid&logoColor=white" alt="ORCID 0000-0002-8514-7196"></a></p>

<p align="center"><a href="#the-question">Question</a> &nbsp;·&nbsp; <a href="#what-came-back">Result</a> &nbsp;·&nbsp; <a href="#walk-through-it">Gallery</a> &nbsp;·&nbsp; <a href="#test-your-own-genes">Your own genes</a> &nbsp;·&nbsp; <a href="#how-it-was-done">Method</a> &nbsp;·&nbsp; <a href="#what-this-does-not-show">Limits</a> &nbsp;·&nbsp; <a href="#check-it-yourself">Check it</a></p>

<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/stats-light.svg">
  <img src="assets/stats-dark.svg" width="100%" alt="267 papers included, 739 published marker genes, mean AUC 0.64 in infarction, 0.73 in sepsis and 0.79 in trauma">
</picture>

<p align="center"><a href="https://sharing-123.github.io/borrowed-signal/"><img src="assets/journey.webp" width="100%" alt="One continuous walk from the human body through a blood vessel to the genes and their results"></a></p>
<p align="center"><sub>One walk through all ten scenes. Every bead and rod from the third scene on is a row of the <a href="data">published tables</a>. <a href="https://sharing-123.github.io/borrowed-signal/">Walk it yourself</a>.</sub></p>

## The question

A patient arrives with chest pain. For years, papers have offered a blood test for that moment, a short list of genes whose activity separates people with myocardial infarction from healthy volunteers. The lists look convincing. They have seldom been asked an awkward question. Would the same genes light up for sepsis, or after a car crash?

We collected 739 genes that 267 articles had proposed as blood markers of infarction. We then measured how well each one separated patients from controls in infarction, in sepsis and in severe trauma, and compared it every time with random genes of the same expression and variance.

## What came back

As a group, the published genes served sepsis and trauma at least as well as they served infarction.

<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/lead-light.svg">
  <img src="assets/lead-dark.svg" width="100%" alt="Published genes lead their random partners by 0.044 in infarction, 0.064 in sepsis and 0.081 in trauma">
</picture>

The genes are not noise. They beat their random partners in all three diseases, and none of 10,000 random sets matched them. The signal is simply not particular to the heart. Its lead was no larger in infarction than elsewhere, and that held in every analysis we ran.

<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/forest-light.svg">
  <img src="assets/forest-dark.svg" width="100%" alt="In all eleven analyses of each disease the interval for D stays above the margin of minus 0.02">
</picture>

These data do not show that the genes are better markers of sepsis. The interval for sepsis touches zero, and on a scale of ranks across the genome the genes stood slightly higher in infarction. The claim we can defend is the smaller one, that no advantage for infarction was found.

## Walk through it

<table>
<tr>
<td width="50%"><img src="assets/body.webp" width="100%" alt="A translucent body with ruby vessels inside a gold dial, crossed by an electrocardiogram"><br><sub><i>The heart.</i> The trace is drawn by hand to show a raised ST segment and carries no patient's data.</sub></td>
<td width="50%"><img src="assets/stream.webp" width="100%" alt="An open blood vessel with red cells, neutrophils and lymphocytes"><br><sub><i>The blood.</i> A plain balance of neutrophil and lymphocyte genes already reached an AUC of 0.73 for infarction.</sub></td>
</tr>
<tr>
<td><img src="assets/library.webp" width="100%" alt="A helix of 739 beads circled by 267 small books"><br><sub><i>The claims.</i> 739 genes on the helix and 267 articles around it. MMP9 appears in 28 of them.</sub></td>
<td><img src="assets/matching.webp" width="100%" alt="Pairs of ruby and pearl columns on a tray"><br><sub><i>The control.</i> Each published gene is set against unpublished genes from the same box of expression and variance.</sub></td>
</tr>
<tr>
<td><img src="assets/sealed.webp" width="100%" alt="Thirteen gold leaves in a glass vault closed by a ruby seal"><br><sub><i>The seal.</i> Thirteen files were hashed before the last three cohorts were analysed.</sub></td>
<td><img src="assets/external.webp" width="100%" alt="Three glass columns filled with ruby, sapphire and gold beads"><br><sub><i>The test.</i> 596 genes in each column, as high as their AUC. On the live page you can look up any of them.</sub></td>
</tr>
<tr>
<td><img src="assets/margin.webp" width="100%" alt="Gold and sapphire rods beyond a red glass gate"><br><sub><i>The margin.</i> The rods are 95% confidence intervals. None of them reaches the red gate at −0.02.</sub></td>
<td><img src="assets/panels.webp" width="100%" alt="Beads above and below a tilted sheet of glass"><br><sub><i>The panels.</i> 190 gene panels. In 83% the score was better for sepsis, though random panels did so in 79%.</sub></td>
</tr>
<tr>
<td><img src="assets/leukocytes.webp" width="100%" alt="Beads sinking around a glass column"><br><sub><i>The source.</i> After adjustment for white cells the mean AUC for infarction fell from 0.63 to 0.52.</sub></td>
<td><img src="assets/mmp25.webp" width="100%" alt="A ruby that loses its colour inside a gold dial"><br><sub><i>The last gene.</i> MMP25 was the only published gene that looked faithful to infarction. In new cohorts it was not.</sub></td>
</tr>
</table>

## Test your own genes

The fastest way is the [notebook](https://colab.research.google.com/github/sharing-123/borrowed-signal/blob/main/borrowed_signal.ipynb), which runs in the browser and already shows every result. On your own machine you need Python 3.11 or later. The gene tables come with the package.

```bash
pip install borrowed-signal
```

```python
import borrowed_signal as bs

bs.compare(["S100A12", "AQP9", "MMP9", "IL1B", "TLR2"]).round(3)
```

```text
            genes    auc  random  excess      d
infarction      5  0.737   0.631   0.107    NaN
sepsis          5  0.849   0.672   0.177  0.071
trauma          5  0.973   0.726   0.246  0.140
```

`excess` is the lead over random partners. `d` is that lead in the other disease minus the lead in infarction. A value clearly below zero would speak for infarction. If you are about to publish a gene list, this takes a minute and may save a reviewer some trouble.

| Call | What you get |
|---|---|
| `bs.compare(genes)` | the table above |
| `bs.excess(genes, cohort)` | one disease, or one of the development cohorts |
| `bs.random_panels(genes, cohort)` | the scores of 2,000 matched random panels |
| `bs.genes()` | the AUC of 9,785 genes in every external cohort |
| `bs.summary()` | the estimates and intervals of the study |

## How it was done

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#0c1a45", "primaryTextColor": "#f3ede2", "primaryBorderColor": "#e6bb6d", "lineColor": "#b08a4e", "fontFamily": "Georgia"}}}%%
flowchart LR
    A[430 articles that mention<br>infarction datasets] --> B[267 articles<br>739 genes]
    B --> C[Four development cohorts<br>fix directions and candidates]
    C --> D{{Seal<br>SHA-256}}
    D --> E[Infarction<br>GSE123342]
    D --> F[Sepsis<br>GSE65682]
    D --> G[Trauma<br>GSE36809]
    E & F & G --> H[AUC of each gene minus<br>random genes of its box]
    H --> I[D, with patients and<br>articles resampled]
```

| Stage | Cohort | Cases | Controls |
|---|---|---|---|
| Development | [GSE48060](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE48060) | 31 with infarction | 21 healthy |
| Development | [GSE60993](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE60993) | 17 with infarction | 7 healthy |
| Development | [GSE57065](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE57065) | 28 with septic shock | 25 healthy |
| Development | [GSE16561](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE16561) | 39 with ischaemic stroke | 24 healthy |
| External | [GSE123342](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE123342) | 67 with infarction | 22 with stable coronary disease |
| External | [GSE65682](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE65682) | 479 with sepsis in intensive care | 42 healthy |
| External | [GSE36809](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE36809) | 168 with severe blunt trauma | 37 healthy |

We first meant to test whether D was above zero. The development cohorts put it near zero, so we changed the hypothesis to one of no advantage, with a margin of −0.02. That happened after we had seen the development data and before any external contrast was computed. The [amendments](frozen/AMANDEMEN.md) list what was added later, and those parts are called post hoc in the paper.

## What this does not show

- No cohort contained people with chest pain who turned out not to have an infarction. They are the patients such a test is meant for.
- The infarction controls had stable coronary disease and the other controls were healthy, which favours sepsis and trauma in raw numbers. Random partners reduce that problem and may not remove it.
- The cohorts differ in severity, age, platform and time of sampling.
- A program read the genes from the articles. In a second sample of 295 pairs, 14 were wrong. That sample had one reading and still awaits an independent second reader.
- The study was not preregistered. The hashes show what was fixed, and nobody outside the team witnessed when. A [record on OSF](https://osf.io/db6p9) was added after the analysis and says so.
- An average over hundreds of genes does not rule out one good combination.

Nothing here is a diagnostic test, and nothing here should change how a patient is treated.

## Check it yourself

```bash
git clone https://github.com/sharing-123/borrowed-signal
cd borrowed-signal
pip install pandas pytest
pytest
```

The tests recompute the main estimates from the gene tables and compare them with [summary.json](results/summary.json), then hash the [frozen files](frozen). The bootstrap needs the expression data, about 2.5 GB from the Gene Expression Omnibus. The scripts that fetched and analysed it are in [frozen/skrip](frozen/skrip), written in Indonesian and kept exactly as they ran.

| Folder | Contents |
|---|---|
| [data](data) | genes by article, AUC by gene, scores by panel, extraction check |
| [results](results) | every estimate with its interval |
| [frozen](frozen) | protocol, amendments, code and hashes |
| [docs](docs) | the 3D page |
| [showcase](showcase) | scripts that draw the figures, record the clips and write the notebook |

<table>
<tr>
<td width="68%">

Please cite this work as Liastuti LD, Rafi MA, Suwana AG. Published blood-gene markers of myocardial infarction perform at least as well for sepsis and trauma in an audit against matched random genes. 2026. [doi.org/10.5281/zenodo.25681389](https://doi.org/10.5281/zenodo.25681389). GitHub offers the same entry under *Cite this repository*.

Expression data come from the [Gene Expression Omnibus](https://www.ncbi.nlm.nih.gov/geo/) and the articles were found through [Europe PMC](https://europepmc.org/). The body and vessels are from the [HuBMAP Human Reference Atlas](https://humanatlas.io/3d-reference-library), CC BY 4.0, simplified and recoloured. The page uses [three.js](https://threejs.org/), Cormorant and Instrument Sans, whose licences are in [docs/vendor](docs/vendor).

Code and tables are under the [MIT licence](LICENSE).

</td>
<td width="32%"><img src="assets/phone.webp" width="100%" alt="The same walk on a phone"></td>
</tr>
</table>
