# NDM Expansion and AMR–Virulence Convergence in Klebsiella: Insights and Caveats from 124,063 Genomes

**Private clean-snapshot candidate — public release and licenses not approved.**

Authors (supplied order): Romen Meitei Lourembam, Nanaocha H. Sharma, Sunil S Thorat, Sarangthem Indira Devi.

This candidate is the reporting-level reproduction resource for a repository-derived cohort of 124,063 included assemblies (18 exclusions). It has no inherited Git history. The full historical workflow archive is held separately by the authors; this snapshot is not an end-to-end genome pipeline.

## Reproduce the affected manuscript outputs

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

## Contents

- [R1H reporting snapshot](releases/r1h/), with [captions](releases/r1h/CAPTIONS.md), table provenance and checksums.
- [Aggregate inputs and accession inclusion manifest](data/reproduction_inputs/r1h_aggregate/); [data dictionary](docs/reproducibility/R1H_AGGREGATE_DATA_DICTIONARY.md).
- [Table reproduction instructions](docs/reproducibility/R1H_AGGREGATE_TABLE_REPRODUCTION.md) and [figure reproduction instructions](docs/reproducibility/R1H_FIGURE_REPRODUCTION.md).
- [Candidate release scope and required approvals](RELEASE_REVIEW.md), [citation draft](CITATION_DRAFT.md) and [licensing status](LICENSE_STATUS.md).

The exporter is provided for provenance but needs authorized access to private source archives not bundled here. The project eligibility, dominant-project removal and modal-category selection were calculated during export and are not independently reselected by the aggregate wrapper. Repository sampling and BioProject concentration limit inference; genomic co-detection does not establish phenotype, clinical hypervirulence or direct transmission. Historical implementation and database provenance gaps remain. No public archive DOI, journal publication or unrestricted license is asserted.
