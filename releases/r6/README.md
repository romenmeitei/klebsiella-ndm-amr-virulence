# Statistical supplement R6
Run python analyse.py from a working copy in Python 3.12 with requirements.txt installed. It overwrites both result tables and figures. The supplementary notes (PDF) are also included.

Source of both epoch CSVs
https://github.com/romenmeitei/klebsiella-ndm-amr-virulence/tree/v1.1.0/data/reproduction_inputs/r1h_aggregate

The label Raw means pooled observations with corrected eligible dates. Each Epoch_project_index applies within one period only. Do not join these indices across periods. The input covers projects contributing ten or more assemblies for project-level analyses.

Table S1 reports percentages. n and positive are the pooled counts. retained columns remove the largest contributor separately in each year. eligible columns pool assemblies from projects meeting the specified minimum. mean_pct weights those same projects equally. low and high are within-period percentile bootstrap limits. Repeated full-cohort and annual-exclusion estimates are independent of the threshold.
Table S2 reports differences in percentage points for 2020–2024 minus 2010–2014. No paired estimates or uncertainty limits for differences are claimed.

These files reproduce comparisons from released counts. The date exception totals in Note S3 and the original denominators in Table 1 come from the separate 124,063-record metadata audit. That table is not distributed here. Its SHA-256 was c89ad2cc88ba3dcbf2024957faa1790dec35de548570dd03b88c3b73ac5ddb91.

Use python agreement.py to regenerate Table_S3.csv from review_counts.csv. The input combines the three group totals reported by the author's local scoring script and the count of source record updates after 27 July 2026 calculated from the review form. Updated entries need not have changed collection dates. This script calculates two-sided 95% Clopper–Pearson limits for the observed all-agreement case only. Individual decisions and the private scoring key are excluded. The reviewed form SHA-256 was 58e8bfb87ced059cf3597d3b6021aa447634bf82be9610fb389d89f8d11860cb. 

Table package includes Table S4 and Figure 3. Run python influence.py after analyse.py. Table S4 measures all changes in percentage points. eligibility_change equals the restricted pooled contrast minus the all-assembly contrast. weight_change equals the equal-project contrast minus the restricted pooled contrast. Adding both changes to pooled gives project_contrast. lower_omission and upper_omission bound all combinations of zero or one project omitted in each period. The omitted projects can differ. These bounds are deterministic sensitivity ranges, not confidence intervals.

The released project identifiers are specific to each period. No individual covariate-adjusted or recurring-project effect is estimated. The omission analysis is exploratory. The R6 package neither contains nor requires the private date-review key.

## Verification
From a working copy, use the following commands in sequence.

    python analyse.py
    python agreement.py
    python influence.py
    python check_tables.py .

The verification script checks S1 and S2 using a separate count-weighted implementation of the same bootstrap, seed and interval convention. The influence script compares algebraic omissions with direct recalculations. Figures are Matplotlib plots of the tabular values. File hashes of figure PDFs may vary with creation times. Validate SHA256SUMS.txt on the unchanged distribution before running scripts.

The input file checksums matched the GitHub v1.1.0 manifest on 31 December 2026. The published accession manifest is data/reproduction_inputs/r1h_aggregate/cohort_accessions.tsv in that repository. The two epoch files contain aggregate records only. Article tables on date reconciliation also rely on audit outputs described in the supplementary notes. Neither the assembly-level matrix nor the review evidence is contained here. This package alone does not reproduce primary data processing, annual exclusions, or source validation.
