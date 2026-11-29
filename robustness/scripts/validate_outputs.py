#!/usr/bin/env python3
"""Independent structural and numerical checks for the robustness rerun."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image


HERE = Path(__file__).resolve()
OUT = HERE.parents[1]
BASE = HERE.parents[2]
ROOT = HERE.parents[4]
CURRENT = BASE / "footprint_overlap_mapping_comparison_20261127"
METHODS = [f"M{i}" for i in range(9)]


def rows(path: Path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    checks: list[dict[str, object]] = []

    def check(name: str, passed: bool, detail: str) -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    configs = rows(OUT / "tables/scenario_configuration_and_provenance.csv")
    metrics = rows(OUT / "tables/full_method_by_scenario_results.csv")
    predictions = rows(OUT / "tables/pixel_level_predictions.csv")
    check("25 scenarios", len(configs) == 25 and len({r["scenario_id"] for r in configs}) == 25, str(len(configs)))
    check("225 method-scenario rows", len(metrics) == 225 and len({(r["scenario_id"], r["method"]) for r in metrics}) == 225, str(len(metrics)))
    check("68,625 pixel predictions", len(predictions) == 25 * 9 * 305, str(len(predictions)))

    accounting_ok = True
    for row in metrics:
        classified = int(row["TP"]) + int(row["FP"]) + int(row["TN"]) + int(row["FN"])
        explicit_other = int(row["unknown"]) + int(row["abstain"]) + int(row["conflict"])
        accounting_ok &= classified == int(row["classified_denominator"])
        accounting_ok &= classified + explicit_other == int(row["reference_population"]) == 305
    check("classification accounting", accounting_ok, "UNKNOWN/ABSTAIN/CONFLICT remain outside confusion counts")

    baseline = {r["method"]: r for r in metrics if r["scenario_id"] == "baseline"}
    expected = {r["method"]: r for r in rows(CURRENT / "tables/representation_consistent_metrics.csv")
                if r["case"] == "Tagagawik" and r["mapping_method"] == "FOOTPRINT_OVERLAP_GRID_ALIGNED"
                and r["overlap_threshold"] == "0.0" and r["population"] == "FROZEN_FIXED" and r["method"] in METHODS}
    exact_counts = all(all(int(baseline[m][k]) == int(expected[m][k]) for k in ("TP", "FP", "TN", "FN")) for m in METHODS)
    check("baseline count cross-check", exact_counts, "all M0–M8")

    new = np.load(OUT / "masks/baseline.npz")
    current = np.load(CURRENT / "provenance/tagagawik_overlap_00_arrays.npz")
    keys = ["V", "M", "valid", "qc", "ignorance", "conflict", *[f"positive_M{i}" for i in range(9)]]
    arrays_exact = all(np.array_equal(new[k], current[k], equal_nan=True) for k in keys)
    check("baseline array identity", arrays_exact, f"{len(keys)} evidence/state arrays")

    artifacts = rows(OUT / "tables/tagagawik_16_pixel_artifact_audit.csv")
    artifact_ok = True
    for method in ("M2", "M4"):
        selected = [r for r in artifacts if r["method"] == method]
        artifact_ok &= len({(r["landsat_row"], r["landsat_col"]) for r in selected}) == 16
        artifact_ok &= all(r["original_category"] == "TN" and r["proposed_category"] == "FP" for r in selected)
        artifact_ok &= int(baseline[method]["TN"]) == 0
    check("16-pixel M2/M4 audit", artifact_ok, "16 unique pixels per method; corrected baseline TN=0")

    frozen = json.loads((OUT / "provenance/frozen_integrity.json").read_text())
    frozen_ok = frozen["unchanged"] and len(frozen["before"]) == 20 and frozen["before"] == frozen["after"]
    frozen_ok &= all(digest(ROOT / path) == value for path, value in frozen["after"].items())
    check("20 frozen hashes", frozen_ok, "before = after = current")

    html = (OUT / "index.html").read_text(encoding="utf-8")
    anchors = ["overview", "method", "artifact", "results", "uncertainty", "comparison", "provenance"]
    check("dashboard anchors", all(f"id='{anchor}'" in html for anchor in anchors), ", ".join(anchors))
    required_assets = [OUT / f"figures/{i:02d}_{name}" for i, name in [
        (1, "updated_f1_heatmap.png"), (2, "method_ranges.png"), (3, "before_after_changes.png"),
        (4, "spatial_scenarios.png"), (5, "stability_classes.png"), (6, "verified_16_pixel_trace.png")]]
    image_ok = True
    for path in required_assets:
        with Image.open(path) as image:
            image.verify()
        image_ok &= path.stat().st_size > 10_000
    check("six scientific figures", image_ok, "PNG decode and minimum size")

    archive = BASE / "robustness_center_distance_archive_20261128"
    archive_ok = (archive / "expanded_m0_m8_sensitivity_20261124").is_dir() and (archive / "nasa_fire_storytelling_dashboard_20261124").is_dir()
    check("legacy archive", archive_ok, str(archive.relative_to(ROOT)))

    passed = sum(bool(c["passed"]) for c in checks)
    report = {"status": "PASS" if passed == len(checks) else "FAIL", "passed": passed, "total": len(checks), "checks": checks}
    (OUT / "provenance/independent_validation.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    output_files = [{"path": str(path.relative_to(OUT)), "bytes": path.stat().st_size, "sha256": digest(path)}
                    for path in sorted(OUT.rglob("*"))
                    if path.is_file() and path.name != "output_hashes.json"]
    (OUT / "provenance/output_hashes.json").write_text(
        json.dumps({"outputs": output_files}, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
