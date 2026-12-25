# Tables

| File | One row for each | Columns |
|---|---|---|
| `article_genes.csv` | article and gene | PubMed ID, HGNC symbol, whether the gene was found in the abstract and in the full text |
| `articles.csv` | included article | PubMed ID, year, DOI, title |
| `genes_external.csv` | gene measured in all external cohorts | see below |
| `genes_development.csv` | gene measured in the main development cohorts | see below |
| `panels.csv` | article with at least three measured genes | AUC of its panel in each disease |
| `extraction_check.csv` | article and gene drawn for checking | round, result of the first reading, empty column for a second reader |

In the gene tables, `published` is 1 for a proposed marker, `articles` counts the articles that proposed it, `direction` is the sign of its effect in the two whole-blood infarction cohorts, and `cell` is its box among 100 combinations of expression and variance. All other columns are the AUC in one cohort, above 0.5 when expression is higher in patients. Names that end in `_adjusted` are adjusted for leukocyte scores.

The tables hold no data about individual patients.
