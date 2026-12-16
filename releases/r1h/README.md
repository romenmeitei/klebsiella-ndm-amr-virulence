# GLOBAL_AMR Phase 5G-R1H — publication asset candidate

**Status: internal candidate; scientific review and redistribution approval pending.**

This bundle preserves the 124,063-assembly cohort and historical production discovery panel. Six candidate tables are byte-identical to the SHA-256 values reported in the successful ws2 R1E standard-reader reproduction (2026-12-14). Table 4's values are unchanged from R145; only architecture counts and first/last years were independently checked by R1D. Tables S2–S7 are archived carry-forwards, not new numerical validations. Figures 1, 2 and S1 are newly generated from Tables 2, 3 and 5, respectively; all other figures are unchanged historical files, stored separately. Do not use this candidate as evidence that all historical assets were independently validated.

## Metadata policy

R1F reported no changes to the R1C candidate analytical values. Normalized country available: 119,836; candidate collection year: 112,827; country and year: 111,456; recorded host: 112,033; candidate classified host: 108,928; isolation source: 91,886; inherited sector: 113,486; conservative sector: 113,247. The conservative sector comparison excludes 239 flagged assignments, without reassigning them. Missing sector: 10,577. All 3,207 supplementary field entries remain quarantined; 78 unmapped country labels, nine historical single-year records, and other semantic uncertainties remain documented. Metadata normalization is not biological validation.

R1E (reported server execution) reproduced 29 analytical tables and the 13-column metadata extraction using PyArrow 26.0.1. R1G (reported server execution) matched 128 historical input checksums, verified 124,063 nonempty usable local paths, and reproduced the historical and corrected selection order and strata. The alternative panel retains 378 original genomes and contains 622 replacements. The original panel is retained; the alternative has not been subjected to downstream protein analysis. File existence and nonzero size are not full FASTA integrity or historical availability verification. The R1F/R1G full server files are not included here; preserve them separately and include in the final provenance archive.

## Layout
- `tables/`: five main and seven supplementary CSV/TSV tables; provenance in `table_provenance.csv`.
- `figures/`: regenerated Figure1, Figure2, FigureS1 (600 dpi PNG, vector PDF, SVG).
- `historical_carry_forward/figures/`: unchanged original figures 3–5 and S2–S5, in archived formats. Historical captions are retained separately.
- `figure_source_data/`: exact plotted values; `figure_numeric_qc.csv` records checks of 120 plotted percentages against the input arrays. Figure S1 also checks numerator/denominator arithmetic.
- `evidence/`: selected R1D change ledgers and evidence. These are internal, accession-linked material and must not be redistributed without review. Country proportions are exploratory, not a new approved manuscript analysis.
- `CAPTIONS.md`: updated captions for affected assets and scope of carry-forwards.
- `build_r1h.py`: figure generation code. Run from extracted directory with Python and pandas, NumPy, Matplotlib installed. Versions recorded in `figure_environment.json`.
- `SHA256SUMS.txt`: integrity manifest for this exact bundle, excluding itself. Verify before regeneration; regenerated graphics may have different byte hashes (format metadata and library versions).

## Interpretation
Temporal epoch comparisons end in 2024; 2025 is shown as separate points and 2026 excluded from these figures. Project-balanced means use the original minimum 10 assemblies per BioProject–epoch rule. Dominant projects are removed within each year before pooling by epoch. Proportions describe deposited assemblies, not population prevalence. Convergence denotes genomic co-detection of yersiniabactin, aerobactin and a carbapenemase, not clinical hypervirulence or proof of transmission. No new significance tests or genomic characterization were performed. Preserve historical release unchanged. Final Methods and public-release approval remain outstanding.
