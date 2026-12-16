#!/usr/bin/env python3
"""Verify the R1H reporting snapshot and reproduce its three revised figures safely."""
import argparse
import csv
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
from importlib.metadata import version
from pathlib import Path
import xml.etree.ElementTree as ET

FIGURES = {"Figure1": 48, "Figure2": 40, "FigureS1": 32}
TABLES = ("Table2.csv", "Table3.csv", "Table5.csv")
VERSIONS = {"numpy": "2.3.5", "pandas": "2.2.3", "matplotlib": "3.10.8"}
MANIFEST_SHA256 = "6068b1226757f2d28c83f5714cf9c00c14b541b7060e478084dd69880ebdb790"
TOL = 1e-10  # absolute percentage-point tolerance, no relative tolerance


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify_snapshot(root):
    manifest = root / "SHA256SUMS.txt"
    require(digest(manifest) == MANIFEST_SHA256, "Unexpected frozen R1H manifest fingerprint")
    entries = {}
    for line in manifest.read_text(encoding="utf-8").splitlines():
        match = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
        require(match is not None, "Malformed checksum entry")
        expected, name = match.groups()
        p = Path(name)
        require(not p.is_absolute() and ".." not in p.parts and name not in entries,
                f"Unsafe or repeated manifest path: {name}")
        target = root / p
        require(target.is_file() and target.resolve().is_relative_to(root), f"Missing or external file: {name}")
        require(digest(target) == expected, f"Checksum mismatch: {name}")
        entries[name] = expected
    require(len(entries) == 51, f"Expected 51 manifest entries, found {len(entries)}")
    require("GITHUB_STAGING.md" in entries and not any(n.startswith("evidence/") for n in entries),
            "Expected the GitHub reporting subset, not the full internal R1H archive")
    actual = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
    require(actual == set(entries) | {"SHA256SUMS.txt"}, "Unexpected snapshot file inventory")
    return entries


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return reader.fieldnames, list(reader)


def compare_points(reference, generated, count):
    rh, rr = read_csv(reference)
    gh, gr = read_csv(generated)
    require(rh == gh and len(rr) == len(gr) == count, f"Schema or row count mismatch: {reference.name}")
    require("Percent" in rh, f"Missing Percent column: {reference.name}")
    maxdiff = 0.0
    seen = set()
    for i, (a, b) in enumerate(zip(rr, gr), 1):
        key = tuple(a[k] for k in rh if k != "Percent")
        require(key not in seen, f"Duplicate point: {reference.name} row {i}")
        seen.add(key)
        require(all(a[k] == b[k] for k in rh if k != "Percent"), f"Point labels/counts differ: {reference.name} row {i}")
        x, y = float(a["Percent"]), float(b["Percent"])
        require(math.isfinite(x) and math.isfinite(y) and abs(x-y) <= TOL,
                f"Point value mismatch: {reference.name} row {i}")
        maxdiff = max(maxdiff, abs(x-y))
    return maxdiff


def check_graphics(directory):
    count = 0
    for name in FIGURES:
        for ext in ("png", "pdf", "svg"):
            p = directory / f"{name}.{ext}"
            require(p.is_file() and p.stat().st_size > 0, f"Missing graphic: {p.name}")
            if ext == "png":
                with p.open("rb") as f:
                    require(f.read(8) == b"\x89PNG\r\n\x1a\n", f"Invalid PNG signature: {p.name}")
            elif ext == "pdf":
                with p.open("rb") as f:
                    require(f.read(5) == b"%PDF-", f"Invalid PDF signature: {p.name}")
            else:
                require(ET.parse(p).getroot().tag == "{http://www.w3.org/2000/svg}svg", f"Invalid SVG root: {p.name}")
            count += 1
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", type=Path, default=Path(__file__).resolve().parents[1] / "releases/r1h")
    parser.add_argument("--out", type=Path, required=True, help="New output directory, outside the release snapshot")
    args = parser.parse_args()
    source = args.release.resolve(strict=True)
    out = args.out.resolve()
    require(not out.exists() and not out.is_relative_to(source), "Output must be a new directory outside the snapshot")
    require(sys.version_info >= (3, 12), "Python 3.12 or later required")
    entries = verify_snapshot(source)
    print(f"PASS: {len(entries)} source checksums", flush=True)
    observed = {name: version(name) for name in VERSIONS}
    require(observed == VERSIONS, f"Dependency mismatch: {observed}; expected {VERSIONS}")
    out.mkdir(parents=True, exist_ok=False)
    (out / "tables").mkdir()
    shutil.copy2(source / "build_r1h.py", out / "build_r1h.py")
    for name in TABLES:
        shutil.copy2(source / "tables" / name, out / "tables" / name)
    subprocess.run([sys.executable, str(out / "build_r1h.py")], cwd=out, check=True)
    differences = {}
    for figure, count in FIGURES.items():
        name = f"{figure}_points.csv"
        differences[figure] = compare_points(source / "figure_source_data" / name, out / "figure_source_data" / name, count)
        print(f"PASS: {figure}: {count} plotted values")
    rh, rr = read_csv(source / "figure_numeric_qc.csv")
    gh, gr = read_csv(out / "figure_numeric_qc.csv")
    require(rh == gh and rr == gr and len(gr) == 26, "Figure numerical QC ledger differs")
    require(all(r["Status"] == "PASS" for r in gr) and sum(int(r["Points"]) for r in gr) == 120,
            "Expected 120 passing numerical checks")
    graphics = check_graphics(out / "figures")
    require(verify_snapshot(source) == entries, "Source snapshot changed during reproduction")
    report = {"status": "PASS", "source_manifest_sha256": digest(source / "SHA256SUMS.txt"),
              "source_files_verified": len(entries), "figure_points": FIGURES, "total_points": 120,
              "max_absolute_percent_difference": differences, "absolute_tolerance_percentage_points": TOL,
              "qc_ledger_rows": len(gr), "graphics_format_checks": graphics,
              "python": sys.version, "dependencies": observed,
              "scope": "Three revised figures from frozen reporting tables; not genome-level reproduction or pixel/byte equivalence"}
    (out / "reproduction_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: 120/120 plotted values; {graphics}/9 graphic format checks; source unchanged")
    print(f"Report: {out / 'reproduction_report.json'}")


if __name__ == "__main__":
    main()
