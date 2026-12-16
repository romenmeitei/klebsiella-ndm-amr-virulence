# R1H aggregate input data dictionary

All files are under `data/reproduction_inputs/r1h_aggregate/`. CSV files use comma delimiters; cohort_accessions.tsv uses tab delimiters. Count units are assemblies (not unique patients, cases or infections). Percentages are calculated as 100 times count / denominator. Multiple features may occur in one assembly. Genomic co-detection does not establish clinical resistance or hypervirulence. Blank numeric entries, where present, indicate unavailable values; the exporter does not impute them.

| File | Rows (excluding header) | Grain and meaning |
|---|---:|---|
| cohort_accessions.tsv | 124081 | Assembly accession with version, and Included (True = analytical cohort; False = acquisition-only exclusion). Sorted by accession. No other fields. The 18 exclusions are not individually classified by reason here. |
| cohort_metric_counts.csv | 23 | One count per Table 1 metric, including metadata availability and sequence feature counts. |
| epoch_pooled_counts.csv | 8 | Four time epochs, each with Raw and Without_annual_dominant counts. Annual dominant projects were removed before pooling by epoch. |
| epoch_eligible_project_counts.csv | 874 | One qualifying project group within an epoch; minimum ten assemblies. |
| sector_pooled_counts.csv | 10 | One conservative sector category, including MISSING and FLAGGED_UNRESOLVED. |
| sector_eligible_project_counts.csv | 867 | One qualifying project group within a classified sector; minimum ten assemblies. Missing and flagged groups do not receive project-balanced statistics. |
| lineage_epoch_counts.csv | 40 | Selected sequence type and epoch; assembly counts, distinct project counts and feature counts. |
| lineage_modal_counts.csv | 80 | Selected sequence type, epoch and category field; dominant category label and its count (preselected from private inputs). |
| architecture_year_bounds.csv | 20 | Frozen Table 4 ST, K locus and carbapenemase family-profile grouping; triple-convergent assembly count and first/last corrected year. |

## Field definitions

- Assembly_Accession: versioned NCBI GCA/GCF assembly identifier. Included: Boolean final analytical inclusion flag.
- Metric: frozen Table 1 display metric; Count: number of assemblies satisfying that metric. In modal files Count refers to the number matching Label. Total: assembly denominator of the row's group.
- Epoch: 2010-2014, 2015-2019, 2020-2024 or 2025. The 2025 period is separate and 2026 is omitted from the epoch comparisons. Analysis: raw counts or counts after removing the largest project within each year (tie broken by original project accession sort order).
- Epoch_project_index and Sector_project_index: sequential group-local indices, used only to distinguish rows. They are not NCBI identifiers and do not identify the same project across different epochs or sectors.
- Sector: inherited sector after conservative screening; MISSING denotes no recorded sector and FLAGGED_UNRESOLVED denotes an assignment withheld from classified-sector comparisons rather than reassigned.
- ST: historical multilocus sequence-type designation; Number_of_BioProjects: count of distinct source projects in the selected lineage–epoch group, not limited to eligible projects.
- K_locus: capsule locus designation; Carb_family_profile: frozen carbapenemase family-profile label. Field: one of K_locus or Carb_family_profile; Label: selected dominant value of that field.
- First_year, Last_year: minimum and maximum corrected available collection year among the selected triple-convergent group. These are not acquisition or release dates.
- Any_carbapenemase, KPC, NDM, OXA48_like, VIM, IMP: counts of assemblies with the corresponding frozen genomic feature flag. Any_carbapenemase denotes at least one of the five analyzed families.
- Yersiniabactin, Aerobactin, Colibactin, RmpADC, rmpA2: counts with the corresponding historical genomic feature flag.
- Aerobactin_Carb: counts with aerobactin and any analyzed carbapenemase; Ybt_Aerobactin_Carb: counts with yersiniabactin, aerobactin and any analyzed carbapenemase; Ybt_Clb_Aerobactin_Carb: counts with all three features (yersiniabactin, colibactin, aerobactin) and any analyzed carbapenemase. These definitions are reporting co-detection flags, not phenotype determinations.
- is_ST11, is_ST147, is_ST258, is_ST307: counts matching the named ST exactly.

The cohort_metric_counts file records the remaining Table 1 genomic features by their displayed metric names. Metadata availability metrics count nonmissing corrected values; they do not imply biological validation. The inherited and conservative sector coverage metrics are distinct. Country and year candidate requires both normalized country and candidate year; host availability is recorded host, not necessarily classified host.

`export_report.json` records the source hashes, runtime and row counts. `SHA256SUMS.txt` covers all other files in this input directory. The original export and test record must be preserved separately from newly regenerated outputs.
