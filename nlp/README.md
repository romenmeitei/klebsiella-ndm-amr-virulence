# NLP reporting supplement — v1.1.0 private review candidate

Associated manuscript: NDM Expansion and AMR–Virulence Convergence in Klebsiella: Insights and Caveats from 124,063 Genomes.

This supplement adds reporting-level reproduction of Phase 5F NLP validation and descriptive Phase 4–5E and metadata-restoration results. It is not a new trained NLP model, external validation or rerun of metadata integration. The v1.0.0 GitHub and Zenodo archive (10.5281/zenodo.25272101) is not changed. Numbering is proposed to preserve existing figures and tables; reorder in final manuscript if required by journal first-citation order.

## Reproduce

Run from the parent directory containing `nlp/`, using an isolated Python 3.12/3.13 environment. Tested with Python 3.13.5 only for this module.

```bash
cd nlp
sha256sum -c SHA256SUMS.txt
python3 -m venv "$HOME/global-amr-nlp-venv"
PY="$HOME/global-amr-nlp-venv/bin/python"
"$PY" -m pip install -r requirements.txt
RUN=$(mktemp -d "$HOME/global-amr-nlp-test-XXXXXX")
"$PY" scripts/reproduce_nlp.py --inputs reproduction_inputs --out "$RUN/reproduced"
cat "$RUN/reproduced/report.json"
sha256sum -c SHA256SUMS.txt
```

Expected: 291 evaluable automatic records; 437 evaluable overall; 172 automatic PMID groups; weighted semantic PPV 0.8246927864; grouped-bootstrap CI [0.7686335850797675, 0.8788014125429647]; weighted correction rate 0.1029287128; ROC-AUC 0.7598662875; average precision 0.8328872697; Brier 0.1703261318; one gate passed. The code checks primary values and historical interval and regenerates six tables, three figure-source tables and four figures (PDF/SVG/600 dpi TIFF/PNG). PDF/SVG render bytes may vary by environment. For comparison compare table values, not graphic file hashes. Original checksums verify immutable inputs and bundled outputs, not the bytes of newly rendered outputs.

## Inputs and scope

- `outcome_counts.csv`: reviewer outcome counts by Phase 5D/5F stratum and category. Accept + Correct = semantic validity; Accept = exact validity; Accept/Correct/Reject = evaluable. The denominator excludes insufficient evidence and not applicable.
- `sampling_counts.csv`: automatic source strata 51 AST, 389 resistance gene; sample 35 and 265. Source counts are historical reported values, not independently derived from the unavailable full v3.2 prediction ledger. Weights are source/sample.
- `score_counts.csv`: exact probability/outcome frequency table over all 437 evaluable 5F records. No categories, publication identifiers, text or linking keys. Because rare score combinations may describe single records, the data are minimized, not guaranteed anonymous.
- `bootstrap_group_counts.csv`: sequential group-local labels and per-category evaluable decision counts, with group order preserved for deterministic 5,000-draw bootstrap (seed 20260812). No PMID or crosswalk; groups may still be small. Score and group counts cannot be joined by an identifier.
- `metadata_counts.csv`: normalized original and corrected metadata counts from R1C recovery summary, fixed cohort n=124,063. The original source count 2,956 excludes three missing-like values counted in the historical R145 table (2,959). These increases reflect restoration and screening, not NLP-derived enrichment or verified biological accuracy.
- `historical_counts.csv`: frozen notebook/archival counts and development metrics; not independently regenerated from the corpus or training data. PMC availability is a retrieval indicator, not evidence of full-text analysis.
- `export_report.json`: workbook and R1C archive SHA-256, record/publication overlap summaries. The private-source exporter can regenerate these six inputs given the authorized workbooks and archive. The historical counts file is a separately transcribed source summary.

## Provenance and review

The original workbooks and all publication text remain private. All Phase 5F adjudications are AI-labelled GPT-5.6 Pro; Reviewer_03 provenance remains unresolved. There is zero reviewed evidence-ID overlap between 5D and 5F but 164 shared PMIDs (324/450 5F records); this is record-level holdout, not publication-independent validation. The 635 accepted/corrected records are publication/cohort-level under the historical scope rule, not genome-level enrichments; the full original Phase 5G ledger was not independently replayed. The bootstrap group counts are computed from the actual Phase 5F automatic evaluable records, and recreate the historical CI exactly. Discrimination/calibration use both strata without weighting; the PR measure is average precision, not trapezoidal PR area. No claim of corpus recall, independent human ground truth, or calibrated performance in a population is made.

This is a private review candidate. Before public release, review rights and confidentiality for the aggregate score/group exports and select source-only historical notebooks from the private archive. Do not upload reviewer workbooks, publication text or original record identifiers. No license is granted to this candidate until separately approved. No repository push or Zenodo deposit has been made. Existing v1.0.0 remains unchanged. See SOURCE_MAP.md and CAPTIONS.md.
