# BioProject weighting changes estimates of temporal trends in carbapenemase and siderophore markers in Klebsiella

Romen Meitei Lourembam, H. Nanaocha Sharma, Sunil S Thorat and Sarangthem Indira Devi

Institute of Bioresources and Sustainable Development, Takyelpat, Imphal 795001, Manipur, India

**Corresponding author**  
Dr. S. Indira Devi, Scientist F · [indira.ibsd@nic.in](mailto:indira.ibsd@nic.in)

**Archived release**  [v1.2.0 on Zenodo](https://doi.org/10.5281/zenodo.25818170) · [GitHub release](https://github.com/romenmeitei/klebsiella-ndm-amr-virulence/releases/tag/v1.2.0)

Version 1.2.0 adds the [statistical supplement](releases/r6/) for the current manuscript. It includes aggregate inputs, analysis and verification scripts, Tables S1–S4, Figures 1–3 and supplementary notes. The date review covers three samples assessed by one author. Individual forms and the scoring key are excluded.

The author list, affiliation and correspondence have been updated. Earlier releases retain their original titles and numbering. The aggregate comparisons do not estimate adjusted temporal effects.

Verify the snapshot with `sha256sum -c SHA256SUMS.txt` before following the [R6 instructions](releases/r6/README.md) in a working copy.

## Earlier reporting workflows through v1.1.0

This repository is the reporting-level reproduction resource for a repository-derived cohort of 124,063 included assemblies (18 exclusions). It has no inherited Git history. The full historical workflow archive is held separately by the authors; this snapshot is not an end-to-end genome pipeline.

## Reproduce historical outputs

From the extracted snapshot root, verify `sha256sum -c SHA256SUMS.txt`, then use Python 3.12 or 3.13 with the pinned direct dependencies. Choose new output directories outside the snapshot.

```bash
python3 -m venv "$HOME/global-amr-release-venv"
PY="$HOME/global-amr-release-venv/bin/python"
"$PY" -m pip install -r environment/requirements-r1h.txt
RUN=$(mktemp -d "$HOME/global-amr-release-test-XXXXXX")
"$PY" scripts/reproduce_r1h_tables_aggregate.py --inputs data/reproduction_inputs/r1h_aggregate --reference releases/r1h/tables --out "$RUN/tables"
"$PY" scripts/reproduce_r1h.py --out "$RUN/figures"
sha256sum -c SHA256SUMS.txt
```

Expected: five recalculated tables (Tables 1–3, 5, S1) plus partial Table 4 verification, 193 rows total, and 120 plotted values across Figures 1, 2 and S1. The table comparison uses frozen display labels/order and pre-aggregated counts; Table 4 checks only group counts and first/last years. Seven historical figures and Tables S2–S7 are carry-forwards, not newly reproduced. The figure checks establish numerical agreement, not pixel/byte equality. The two workflows use frozen references separately; figure regeneration does not consume the newly regenerated tables.

## NLP and metadata validation — new in v1.1.0

The NLP module includes Tables 6 and S8–S12,
Figures 6 and S6–S8, minimized validation inputs,
reporting scripts and selected historical source references.

See [NLP reproduction instructions](nlp/README.md),
[table and figure captions](nlp/CAPTIONS.md) and
[historical source documentation](nlp/historical_source/README.md).

The independently tested workflow reproduces 12 reporting
metrics, nine CSV tables and four figures in four formats.
Three of four automatic NLP acceptance gates failed.
Automated genome-level NLP enrichment was withheld.

The historical source files are reference material, not a
newly executed end-to-end pipeline. The Phase 5F evaluation
used AI-labelled adjudication and record-level holdout.

The approval record for v1.1.0 supersedes private-review
wording retained in the frozen NLP source packages.

## Contents

- [R1H reporting snapshot](releases/r1h/), with [captions](releases/r1h/CAPTIONS.md), table provenance and checksums.
- [Aggregate inputs and accession inclusion manifest](data/reproduction_inputs/r1h_aggregate/); [data dictionary](docs/reproducibility/R1H_AGGREGATE_DATA_DICTIONARY.md).
- [Table reproduction instructions](docs/reproducibility/R1H_AGGREGATE_TABLE_REPRODUCTION.md) and [figure reproduction instructions](docs/reproducibility/R1H_FIGURE_REPRODUCTION.md).
- [Release scope and approval record](RELEASE_REVIEW.md), [citation metadata](CITATION.cff), [license scope](LICENSE_STATUS.md) and [release notes](RELEASE_NOTES.md).

The exporter is provided for provenance but needs authorized access to private source archives not bundled here. The project eligibility, dominant-project removal and modal-category selection were calculated during export and are not independently reselected by the aggregate wrapper. Repository sampling and BioProject concentration limit inference; genomic co-detection does not establish phenotype, clinical hypervirulence or direct transmission. Historical implementation and database provenance gaps remain. The previous v1.0.0 archive is available at https://doi.org/10.5281/zenodo.25272101.

## Licensing and citation

MIT applies to eligible original code identified in [LICENSE_STATUS.md](LICENSE_STATUS.md); CC BY 4.0 applies to eligible original research data and figures identified there. Third-party materials and other rights are not relicensed. Scientific, coauthor, redistribution and licensing approvals and authorization for public release and archival deposit were supplied on 2026-12-16. Historical frozen files retain their original review-status wording and checksums; current authorization is recorded here and in RELEASE_REVIEW.md. Cite this resource separately from the associated manuscript. NLP-specific publication approval was supplied on 2026-12-17.
