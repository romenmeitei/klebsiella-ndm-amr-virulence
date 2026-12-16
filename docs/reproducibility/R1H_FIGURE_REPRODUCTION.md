# R1H figure reproduction

Private candidate; public release approval pending.

From the root of a clean checkout, use Python 3.12 or 3.13 (the original R1H plotting run used 3.13.5). Install the three pinned direct dependencies in an isolated environment:

```bash
python3 -m venv "$HOME/global-amr-r1h-venv"
"$HOME/global-amr-r1h-venv/bin/python" -m pip install -r environment/requirements-r1h.txt
"$HOME/global-amr-r1h-venv/bin/python" scripts/reproduce_r1h.py --out "$HOME/global-amr-r1h-reproduced"
```

Use a new output directory for each run. The wrapper verifies all 51 source manifest entries and the 52-file reporting subset, copies the unchanged plotting script and Tables 2, 3 and 5 into the output directory, then runs the original plotting code in that separate directory. It compares the 120 regenerated point values against the frozen point tables (exact labels and counts; absolute tolerance 1e-10 percentage points), requires the same 26 numerical QC ledger rows, checks nine graphics for file presence and basic format, and verifies the source snapshot again. See `reproduction_report.json` in the output directory. No private evidence directory, genome files, network retrieval of research data, or Google Drive mount is needed. Package installation may require internet access.

The direct dependency pins are not a full transitive or operating-system lock. PNG/PDF/SVG byte equality and pixel-level equivalence are not required or established. Basic file-format checks are not a visual review. This workflow reproduces only Figures 1, 2 and S1 from frozen reporting tables, not the upstream statistical tables or seven historical carry-forward figures. The original R1E analytical reproduction remains separate, with accession-linked inputs subject to redistribution review. It does not establish clinical phenotypes, population prevalence or transmission. Historical implementation gaps remain documented under `docs/provenance/`.
