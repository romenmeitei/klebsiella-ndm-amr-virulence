# R1H aggregate table reproduction — private review candidate

**Not approved for public release.** This is a derived reporting input package, not a complete genome-level analytical dataset. It does not contain raw sequences, per-accession AMR/virulence profiles, BioSample identifiers, BioProject accessions, detailed specimen descriptions, individual dates, country labels or local paths. The accession manifest has only versioned assembly accessions and the inclusion flag, and has no row link to the statistical files. Grouped data can nevertheless be linkable to public records, and source attribution and redistribution remain subject to approval. The minimum project size is the original analysis threshold, not a formal anonymization guarantee.

## Run from the root of a clean checkout

Use Python 3.12 or 3.13 with `numpy==2.3.5` and `pandas==2.2.3`; the existing `environment/requirements-r1h.txt` also installs the figure dependency Matplotlib. A fresh output directory is mandatory.

```bash
python3 -m venv "$HOME/global-amr-aggregate-venv"
"$HOME/global-amr-aggregate-venv/bin/python" -m pip install -r environment/requirements-r1h.txt
"$HOME/global-amr-aggregate-venv/bin/python" scripts/reproduce_r1h_tables_aggregate.py \
  --inputs data/reproduction_inputs/r1h_aggregate \
  --reference releases/r1h/tables \
  --out "$HOME/global-amr-aggregate-reproduced"
```

The wrapper validates the input checksum manifest, the accession list and grouped inputs, calculates reporting values and compares the six affected tables with frozen R1H references. Display labels, row order and notes are retained from the frozen tables. Numerical tolerance is absolute 1e-9 in reported units, with missing numeric entries compared as missing and text compared exactly (missing text treated as blank). Table 4 checks only the 20 group counts and their first/last collection years; all other fields are retained from the frozen reference. Tables S2–S7 are not regenerated. Table 3 modal category labels/counts and distinct project counts are precomputed by the export; the wrapper recalculates associated percentages, not the winning categories or distinct-project assignments. Similarly the annual dominant-project removal and eligibility decisions are performed in the exporter; the wrapper recalculates percentages and project summaries from their resulting pooled and eligible-group counts. This establishes reporting arithmetic, not independent genomic analysis. The GH07 figure workflow separately reproduces the three revised figures.

## Source derivation with authorized private archive access

`export_r1h_aggregate_inputs.py` verifies the original R1E reproduction ZIP and R1H ZIP checksums, the internal R1E bundle manifest, and the one-to-one cohort joins. It reads the archived extracted metadata CSV in the verified R1E kit (reported to match the standard PyArrow extraction). It does not rerun the Parquet reader. Source archive access is governed by the existing private release review.

```bash
python scripts/export_r1h_aggregate_inputs.py \
  --kit /path/to/GLOBAL_AMR_R1D_Standard_Reader_Reproduction.zip \
  --r1h /path/to/GLOBAL_AMR_R1H_Publication_Candidate.zip \
  --out /path/to/new_private_export
```

Use the same library versions as the recorded local test. The exporter calculates the original analysis rules (minimum ten genomes per BioProject–epoch or BioProject–sector; annual dominant project removed before epoch pooling with lexicographic project tie-break; conservative sector flags retained separately; lineage modal counts selected in historical value_counts order). All small project rows are omitted from the project-level exports, but their contributions remain in the pooled totals. Project indices are local within each epoch or sector, are not crosswalks, and are not anonymous identifiers. Detailed project selection, original cohort filtering, and mode selection remain auditable with authorized original inputs. The archive-level verification does not establish historical biological metadata validity. No alternate discovery-panel proteome analysis is provided.

See `R1H_AGGREGATE_DATA_DICTIONARY.md` for the input schema and `docs/provenance/GH08C_LOCAL_AGGREGATE_TEST.json` for the locally observed result. Do not conflate this candidate with a public dataset, or with the earlier reported R1E standard-reader 29-table verification.
