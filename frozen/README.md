# Frozen files

Everything in this folder is kept byte for byte, in the Indonesian in which it was written.

[hashes.csv](hashes.csv) holds the SHA-256 of the 13 files that were sealed on 25 December 2026 at 13:54 (UTC+7), before any contrast in the three external cohorts was computed. Nine of them are here and the tests hash them again. The other four are not included. The list of genes and the two reading samples quote sentences from the articles, so they appear in [data](../data) without those sentences and with English column names. The fourth is the public [HGNC](https://www.genenames.org/) table of gene symbols.

One script was corrected after the seal and before any external result was seen, because it missed 45 samples whose titles spelled "Subject" with a capital letter. The old hash is kept in [BEKU.json](hasil/BEKU.json) and the reason in [AMANDEMEN.md](AMANDEMEN.md).

| File | Purpose |
|---|---|
| `PROTOKOL.md` | the protocol |
| `AMANDEMEN.md` | what changed later, and when |
| `skrip/00` to `03` | download, search, full texts and abstracts |
| `skrip/04_ekstrak.py` | reads the genes from the articles |
| `skrip/05` to `08` | cohorts, samples for checking, AUC and bootstrap |
| `skrip/10_lanjut.py` | leukocyte adjustment, candidates and panels |
| `skrip/11` and `11b` | post hoc analyses |
