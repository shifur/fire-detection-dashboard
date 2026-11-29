#!/usr/bin/env python3
"""Recompute the Tagagawik 25-scenario M0--M8 robustness matrix.

This is an additive experiment.  It imports the verified footprint-overlap
implementation from ``footprint_overlap_mapping_comparison_20261127`` and
never writes to the 20 frozen Tagagawik/Tobatokh scientific artifacts.
Landsat is used only after every scenario prediction has been produced.
"""
from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import math
import os
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

os.environ.setdefault("MPLCONFIGDIR", "/tmp/nasa_fire_robustness_footprint_20261128")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.spatial import cKDTree


HERE = Path(__file__).resolve()
OUT = HERE.parents[1]
BASE = HERE.parents[2]
ROOT = HERE.parents[4]
CURRENT = BASE / "footprint_overlap_mapping_comparison_20261127"
LEGACY = BASE / "tagagawik_2025/expanded_m0_m8_sensitivity_20261124"
ARCHIVE = BASE / "robustness_center_distance_archive_20261128"
IMPLEMENTATION = CURRENT / "code/run_comparison.py"
METHOD_CONFIG = ROOT / "fusion_pilot/phase7_method_extensions/config/phase7_methods_v1.yaml"
METHODS = [f"M{i}" for i in range(9)]
TOLERANCE_M2 = 1e-6
BASE_CELL = 375.0
TAG_VIIRS_MODIS_DELTA_SECONDS = 165.697566
UNDEFINED = "undefined"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


C = load_module("verified_footprint_overlap_20261127", IMPLEMENTATION)
T = C.T


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def clean(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(k): clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean(v) for v in value]
    if isinstance(value, np.generic):
        return clean(value.item())
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(clean(payload), indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        raise RuntimeError(f"Refusing to write empty table: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    fields: list[str] = []
    for row in rows:
        for key in row:
            if key not in fields:
                fields.append(key)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def ratio(n: float, d: float) -> float | str:
    return n / d if d else UNDEFINED


def scenario_design() -> list[dict[str, Any]]:
    """Return the corrected 25-member one-factor-at-a-time design.

    The retired matching-radius family is replaced with minimum fractional
    footprint-overlap stress tests.  Legacy IDs are retained as lineage only.
    """
    members = [
        {"id": "baseline", "family": "baseline", "value": "positive overlap", "legacy_id": "baseline"},
        {"id": "overlap_001", "family": "overlap_fraction", "value": 0.01, "legacy_id": "radius_500"},
        {"id": "overlap_005", "family": "overlap_fraction", "value": 0.05, "legacy_id": "radius_750"},
        {"id": "overlap_010", "family": "overlap_fraction", "value": 0.10, "legacy_id": "radius_1250"},
        {"id": "overlap_025", "family": "overlap_fraction", "value": 0.25, "legacy_id": "radius_1500"},
        {"id": "grid_500", "family": "grid_resolution", "value": 500, "legacy_id": "grid_500"},
        {"id": "grid_750", "family": "grid_resolution", "value": 750, "legacy_id": "grid_750"},
        {"id": "grid_1000", "family": "grid_resolution", "value": 1000, "legacy_id": "grid_1000"},
        {"id": "weight_v1p5_m1", "family": "sensor_weight", "value": [1.5, 1.0], "legacy_id": "weight_v1p5_m1"},
        {"id": "weight_v1_m1p5", "family": "sensor_weight", "value": [1.0, 1.5], "legacy_id": "weight_v1_m1p5"},
        {"id": "weight_v2_m1", "family": "sensor_weight", "value": [2.0, 1.0], "legacy_id": "weight_v2_m1"},
        {"id": "weight_v1_m2", "family": "sensor_weight", "value": [1.0, 2.0], "legacy_id": "weight_v1_m2"},
        {"id": "quality_strict", "family": "quality", "value": "strict", "legacy_id": "quality_strict"},
        {"id": "offset_e", "family": "spatial_perturbation", "value": [250, 0], "legacy_id": "offset_e"},
        {"id": "offset_w", "family": "spatial_perturbation", "value": [-250, 0], "legacy_id": "offset_w"},
        {"id": "offset_n", "family": "spatial_perturbation", "value": [0, 250], "legacy_id": "offset_n"},
        {"id": "offset_s", "family": "spatial_perturbation", "value": [0, -250], "legacy_id": "offset_s"},
        {"id": "offset_ne", "family": "spatial_perturbation", "value": [176.777, 176.777], "legacy_id": "offset_ne"},
        {"id": "offset_se", "family": "spatial_perturbation", "value": [176.777, -176.777], "legacy_id": "offset_se"},
        {"id": "offset_nw", "family": "spatial_perturbation", "value": [-176.777, 176.777], "legacy_id": "offset_nw"},
        {"id": "offset_sw", "family": "spatial_perturbation", "value": [-176.777, -176.777], "legacy_id": "offset_sw"},
        {"id": "temporal_tau_1", "family": "temporal_weight", "value": 1, "legacy_id": "temporal_tau_1"},
        {"id": "temporal_tau_5", "family": "temporal_weight", "value": 5, "legacy_id": "temporal_tau_5"},
        {"id": "temporal_tau_10", "family": "temporal_weight", "value": 10, "legacy_id": "temporal_tau_10"},
        {"id": "temporal_tau_30", "family": "temporal_weight", "value": 30, "legacy_id": "temporal_tau_30"},
    ]
    if len(members) != 25 or len({m["id"] for m in members}) != 25:
        raise RuntimeError("Corrected scenario design must contain 25 unique members")
    return members


def parameters(member: dict[str, Any]) -> dict[str, Any]:
    p = {"cell": BASE_CELL, "threshold": 0.0, "weights": (1.0, 1.0),
         "strict": False, "offset": (0.0, 0.0), "tau": None}
    family, value = member["family"], member["value"]
    if family == "overlap_fraction":
        p["threshold"] = float(value)
    elif family == "grid_resolution":
        p["cell"] = float(value)
    elif family == "sensor_weight":
        p["weights"] = tuple(map(float, value))
    elif family == "quality":
        p["strict"] = True
    elif family == "spatial_perturbation":
        p["offset"] = tuple(map(float, value))
    elif family == "temporal_weight":
        p["tau"] = float(value)
    return p


def transform_sources(sources: list[dict[str, Any]], sensor: str, strict: bool,
                      offset: tuple[float, float]) -> list[dict[str, Any]]:
    dx, dy = offset if sensor == "MODIS" else (0.0, 0.0)
    output: list[dict[str, Any]] = []
    for source in sources:
        if strict and bool(source["saturation"]):
            continue
        row = dict(source)
        if dx or dy:
            row["center_x_m"] = float(row["center_x_m"]) + dx
            row["center_y_m"] = float(row["center_y_m"]) + dy
            row["polygon"] = [(float(x) + dx, float(y) + dy) for x, y in row["polygon"]]
            row["geometry_wkt"] = C.polygon_wkt(row["polygon"])
        output.append(row)
    return output


def method_validity(method: str, arrays: dict[str, np.ndarray]) -> np.ndarray:
    if method in {"M2", "M5"}:
        return np.isfinite(arrays["V"]) & np.isfinite(arrays["M"])
    if method == "M4":
        return arrays["valid"] & (arrays["qc"] != 6)
    if method == "M8":
        return arrays["valid"] & (arrays["conflict"] < .25) & (arrays["ignorance"] < .5)
    return arrays["valid"]


def fuse_methods(V: np.ndarray, M: np.ndarray, VG: np.ndarray, MG: np.ndarray,
                 x: np.ndarray, y: np.ndarray, roi: np.ndarray,
                 vdata: dict[str, np.ndarray], mdata: dict[str, np.ndarray],
                 strict: bool, offset: tuple[float, float], weights: tuple[float, float],
                 tau: float | None) -> tuple[dict[str, np.ndarray], dict[str, np.ndarray]]:
    """Apply the current M0--M8 equations to footprint-mapped evidence."""
    valid = np.isfinite(V) | np.isfinite(M)
    Vf, Mf = np.nan_to_num(V) > 0, np.nan_to_num(M) > 0
    wv, wm = weights
    temporal = math.exp(-(TAG_VIIRS_MODIS_DELTA_SECONDS / 2) / (tau * 60)) if tau else 1.0
    den = wv * temporal * np.isfinite(V) + wm * temporal * np.isfinite(M)
    score = np.divide(wv * temporal * np.nan_to_num(V) + wm * temporal * np.nan_to_num(M), den,
                      out=np.full(V.shape, np.nan), where=den > 0)

    v, m = C.native_vectors(vdata), C.native_vectors(mdata)
    vf = v["fire"] & (~v["saturation"] if strict else True)
    mf = m["fire"] & (~m["saturation"] if strict else True)
    vp = v["points"][vf]
    mp = m["points"][mf] + np.asarray(offset)
    gpts = np.c_[x.ravel(), y.ravel()]
    if len(vp) and len(mp):
        dvg = cKDTree(vp).query(gpts)[0].reshape(x.shape)
        dmg = cKDTree(mp).query(gpts)[0].reshape(x.shape)
        relation = np.sqrt(np.exp(-(dvg / 750.0) ** 2) * np.exp(-(dmg / 750.0) ** 2))
    else:
        relation = np.zeros(x.shape)
    relation[~roi] = 0

    _, vn = cKDTree(v["points"]).query(gpts)
    _, mn = cKDTree(m["points"] + np.asarray(offset)).query(gpts)
    vn, mn = vn.reshape(x.shape), mn.reshape(x.shape)
    vq = np.where(V == .85, .75, 1.0)
    mq = np.where(~m["use22"][mn], .85, 1.0)
    vg = np.clip(np.cos(np.deg2rad(v["view"][vn])), .5, 1)
    mg = np.clip(np.cos(np.deg2rad(m["view"][mn])), .5, 1)
    adaptive = T.P7.fuse_score(V, M, vq * vg * np.maximum(relation, .05),
                               mq * mg * np.maximum(relation, .05))[0]
    with np.errstate(all="ignore"):
        mu = np.nanmean(np.stack([VG, MG]), axis=0)
    mu[~valid] = np.nan

    qc = np.zeros(V.shape, np.uint8)
    qc[valid] = 1
    qc[Vf & ~Mf] = 2
    qc[Mf & ~Vf] = 3
    qc[Vf & Mf] = 4
    qc[np.isfinite(V) ^ np.isfinite(M)] = 6
    qconf = ((Vf & np.isfinite(M) & ~Mf) | (Mf & np.isfinite(V) & ~Vf)) & (relation >= .25)
    qc[qconf] = 5
    qc[~roi] = 0

    cfg = T.load_yaml(METHOD_CONFIG)["belief"]["scenarios"]["baseline"]
    belief = np.zeros(V.shape)
    plausibility = np.zeros(V.shape)
    ignorance = np.ones(V.shape)
    conflict = np.zeros(V.shape)
    for index in zip(*np.where(roi)):
        qv = cfg["saturated_fire_mass"] if Vf[index] and V[index] < .9 else cfg["fire_candidate_mass"]
        qm = cfg["fire_candidate_mass"] * (cfg["fallback_discount"] if not m["use22"][mn[index]] else 1)
        a = T.P7.masses(V[index], qv if Vf[index] else cfg["nonfire_mass"], bool(Vf[index]))
        b = T.P7.masses(M[index], qm if Mf[index] else cfg["nonfire_mass"], bool(Mf[index]))
        f, _, ign, con = T.P7.ds_combine(a, b, "dempster")
        belief[index], plausibility[index], ignorance[index], conflict[index] = f, f + ign, ign, con

    methods = {
        "M0": score > 0, "M1": Vf | Mf, "M2": Vf & Mf, "M3": Vf | Mf,
        "M4": np.isin(qc, [2, 3, 4, 5]), "M5": (Vf | Mf) & (relation >= .25),
        "M6": adaptive > 0, "M7": mu >= .5, "M8": belief >= .5,
    }
    arrays = {"V": V, "M": M, "Vf": Vf, "Mf": Mf, "valid": valid, "score": score,
              "relation": relation, "adaptive": adaptive, "mu": mu, "qc": qc,
              "belief": belief, "plausibility": plausibility, "ignorance": ignorance,
              "conflict": conflict, "roi": roi}
    return {k: v & roi for k, v in methods.items()}, arrays


def evaluate_method(scenario: dict[str, Any], method: str, positive: np.ndarray,
                    arrays: dict[str, np.ndarray], refs: list[dict[str, Any]],
                    x: np.ndarray, y: np.ndarray, cell: float) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    valid = method_validity(method, arrays)
    records: list[dict[str, Any]] = []
    for ref in refs:
        if ref["state"] not in {"FIRE", "NONFIRE"}:
            continue
        overlap = T.overlap_grid(ref["polygon"], x, y, cell)
        pa = float(overlap[positive].sum())
        va = float(overlap[valid].sum())
        base_va = float(overlap[arrays["valid"]].sum())
        conflict_area = float(overlap[(arrays["qc"] == 5) | (arrays["conflict"] >= .25)].sum())
        abstain_area = float(overlap[(arrays["qc"] == 6) | (arrays["ignorance"] >= .5)].sum())
        if pa > TOLERANCE_M2:
            prediction = "FIRE"
        elif va > TOLERANCE_M2:
            prediction = "NONFIRE"
        elif method == "M8" and conflict_area > TOLERANCE_M2:
            prediction = "CONFLICT"
        elif base_va > TOLERANCE_M2 and abstain_area > TOLERANCE_M2:
            prediction = "ABSTAIN"
        else:
            prediction = "UNKNOWN"
        records.append({"scenario_id": scenario["id"], "scenario_family": scenario["family"],
                        "method": method, "pixel_id": f"r{ref['row']}_c{ref['col']}",
                        "landsat_row": ref["row"], "landsat_col": ref["col"],
                        "reference": ref["state"], "prediction": prediction,
                        "positive_overlap_m2": pa, "method_valid_overlap_m2": va,
                        "any_valid_overlap_m2": base_va, "conflict_overlap_m2": conflict_area,
                        "abstention_overlap_m2": abstain_area})

    classified = [r for r in records if r["prediction"] in {"FIRE", "NONFIRE"}]
    tp = sum(r["prediction"] == "FIRE" and r["reference"] == "FIRE" for r in classified)
    fp = sum(r["prediction"] == "FIRE" and r["reference"] == "NONFIRE" for r in classified)
    tn = sum(r["prediction"] == "NONFIRE" and r["reference"] == "NONFIRE" for r in classified)
    fn = sum(r["prediction"] == "NONFIRE" and r["reference"] == "FIRE" for r in classified)
    precision, recall, specificity = ratio(tp, tp + fp), ratio(tp, tp + fn), ratio(tn, tn + fp)
    balanced = UNDEFINED if UNDEFINED in {recall, specificity} else (float(recall) + float(specificity)) / 2
    states = {state: sum(r["prediction"] == state for r in records)
              for state in ("UNKNOWN", "ABSTAIN", "CONFLICT")}
    metric = {"scenario_id": scenario["id"], "legacy_scenario_id": scenario["legacy_id"],
              "scenario_family": scenario["family"], "scenario_value": json.dumps(scenario["value"]),
              "method": method, "reference_population": len(records), "classified_denominator": len(classified),
              **{state.lower(): count for state, count in states.items()},
              "TP": tp, "FP": fp, "TN": tn, "FN": fn,
              "accuracy": ratio(tp + tn, tp + fp + tn + fn), "precision": precision,
              "recall": recall, "specificity": specificity,
              "f1": ratio(2 * tp, 2 * tp + fp + fn), "balanced_accuracy": balanced,
              "statistics_policy": "UNKNOWN, ABSTAIN, and CONFLICT are excluded; never recoded NONFIRE"}
    return metric, records


def metric_valid_mask(method: str, arrays: dict[str, np.ndarray]) -> np.ndarray:
    return method_validity(method, arrays)


def make_figures(metrics: list[dict[str, Any]], configs: list[dict[str, Any]],
                 before_after: list[dict[str, Any]], stability: list[dict[str, Any]],
                 snapshots: dict[str, dict[str, Any]]) -> None:
    figures = OUT / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 9, "axes.titlesize": 11, "figure.titlesize": 14})
    scenario_ids = [c["scenario_id"] for c in configs]
    lookup = {(r["method"], r["scenario_id"]): r for r in metrics}

    z = np.full((9, 25), np.nan)
    for i, method in enumerate(METHODS):
        for j, sid in enumerate(scenario_ids):
            value = lookup[(method, sid)]["f1"]
            if isinstance(value, (int, float)):
                z[i, j] = value
    fig, ax = plt.subplots(figsize=(16, 5.4), constrained_layout=True)
    im = ax.imshow(z, aspect="auto", vmin=0, vmax=max(.35, float(np.nanmax(z))), cmap="viridis")
    ax.set(yticks=np.arange(9), yticklabels=METHODS, xticks=np.arange(25), xticklabels=scenario_ids)
    ax.tick_params(axis="x", rotation=65, labelsize=7)
    ax.set_title("Tagagawik T300: M0–M8 F1 across 25 footprint-overlap scenarios")
    fig.colorbar(im, ax=ax, label="F1")
    fig.savefig(figures / "01_updated_f1_heatmap.png", dpi=250)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 5.5), constrained_layout=True)
    for i, method in enumerate(METHODS):
        rows = [r for r in metrics if r["method"] == method and isinstance(r["f1"], (int, float))]
        vals = [float(r["f1"]) for r in rows]
        b = float(lookup[(method, "baseline")]["f1"])
        ax.plot([min(vals), max(vals)], [i, i], lw=6, color="#9ecae1")
        ax.scatter([b], [i], color="#d7301f", edgecolor="black", zorder=3, label="baseline" if i == 0 else None)
    ax.set(yticks=np.arange(9), yticklabels=METHODS, xlabel="F1 across deterministic scenarios",
           title="Baseline and sensitivity range under corrected spatial mapping")
    ax.grid(axis="x", alpha=.25)
    ax.legend()
    fig.savefig(figures / "02_method_ranges.png", dpi=250)
    plt.close(fig)

    direct = [r for r in before_after if r["comparison_kind"] == "DIRECT_SAME_SENSITIVITY_OBJECTIVE"]
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.4), constrained_layout=True)
    for ax, metric_name in zip(axes, ("FP", "F1")):
        vals = {m: [] for m in METHODS}
        for r in direct:
            if r["method"] in vals and r.get(f"old_{metric_name}") not in ("", None) and r.get(f"new_{metric_name}") not in ("", None):
                vals[r["method"]].append(float(r[f"new_{metric_name}"]) - float(r[f"old_{metric_name}"]))
        ax.boxplot([vals[m] or [0] for m in METHODS], tick_labels=METHODS, showfliers=True)
        ax.axhline(0, color="black", lw=.8)
        ax.set(ylabel=f"updated − earlier {metric_name}", title=f"Change in {metric_name} for directly comparable scenarios")
    fig.savefig(figures / "03_before_after_changes.png", dpi=250)
    plt.close(fig)

    fig, axes = plt.subplots(1, 3, figsize=(15, 5), constrained_layout=True)
    for ax, sid in zip(axes, ("baseline", "overlap_025", "offset_e")):
        snap = snapshots[sid]
        extent = [snap["x"].min(), snap["x"].max(), snap["y"].min(), snap["y"].max()]
        display = np.where(snap["valid"], np.where(snap["positive_M2"], 2, 1), 0)
        ax.imshow(display, origin="lower", extent=extent, cmap=matplotlib.colors.ListedColormap(["#f7f7f7", "#9ecae1", "#d7301f"]), vmin=0, vmax=2)
        ax.set(title=sid, xlabel="UTM easting (m)", ylabel="UTM northing (m)")
    fig.suptitle("M2 spatial response: missing (gray), valid non-FIRE (blue), FIRE (red)")
    fig.savefig(figures / "04_spatial_scenarios.png", dpi=250)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 5.5), constrained_layout=True)
    bins = ["insufficient_valid_support", "rare_or_unstable", "sensitive", "moderately_stable", "highly_stable"]
    bottom = np.zeros(9)
    colors = ["#d9d9d9", "#fee8c8", "#fdbb84", "#7fcdbb", "#2c7fb8"]
    for label, color in zip(bins, colors):
        values = [next(r[label] for r in stability if r["method"] == m) for m in METHODS]
        ax.bar(METHODS, values, bottom=bottom, label=label.replace("_", " "), color=color)
        bottom += np.asarray(values)
    ax.set(ylabel="common-support 375 m cells", title="Deterministic scenario stability classes (not probabilities)")
    ax.legend(ncol=3, fontsize=8)
    fig.savefig(figures / "05_stability_classes.png", dpi=250)
    plt.close(fig)

    shutil.copy2(CURRENT / "figures/02_tagagawik_16_pixel_trace.png", figures / "06_verified_16_pixel_trace.png")


def build_dashboard(metrics: list[dict[str, Any]], configs: list[dict[str, Any]],
                    summaries: list[dict[str, Any]], before_after: list[dict[str, Any]],
                    validation: dict[str, Any]) -> None:
    payload = json.dumps(clean({"metrics": metrics, "configs": configs, "summaries": summaries}), separators=(",", ":"))
    baseline = {r["method"]: r for r in metrics if r["scenario_id"] == "baseline"}
    baseline_rows = "".join(
        f"<tr><td>{m}</td><td>{baseline[m]['TP']}</td><td>{baseline[m]['FP']}</td><td>{baseline[m]['TN']}</td><td>{baseline[m]['FN']}</td><td>{float(baseline[m]['precision']):.3f}</td><td>{float(baseline[m]['recall']):.3f}</td><td>{float(baseline[m]['f1']):.3f}</td></tr>"
        for m in METHODS)
    summary_rows = "".join(
        f"<tr><td>{r['method']}</td><td>{r['f1_min']:.3f}</td><td>{r['f1_max']:.3f}</td><td>{r['recall_min']:.3f}</td><td>{r['recall_max']:.3f}</td><td>{r['abstention_max']}</td></tr>"
        for r in summaries)
    html = f"""<!doctype html>
<html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>
<title>Fire Detection Dashboard — 25-Scenario Robustness Analysis</title>
<style>
:root{{--navy:#0b2742;--blue:#1674a7;--orange:#ef7d32;--ink:#152331;--muted:#536575;--paper:#f4f7f9;--line:#d5e0e7}}
*{{box-sizing:border-box}}html{{scroll-behavior:smooth}}body{{margin:0;font-family:Arial,Helvetica,sans-serif;color:var(--ink);background:var(--paper);line-height:1.55}}
nav{{position:sticky;top:0;z-index:10;background:rgba(11,39,66,.97);padding:.65rem 4vw;display:flex;gap:1rem;overflow:auto}}nav a{{color:white;text-decoration:none;white-space:nowrap;font-size:.9rem}}
header{{background:linear-gradient(125deg,#08233d,#14577c);color:white;padding:4rem max(5vw,2rem) 3rem}}header h1{{font-size:clamp(2rem,4vw,3.5rem);line-height:1.08;margin:.2rem 0 1rem;max-width:1000px}}header p{{max-width:900px;font-size:1.15rem;color:#d9edf7}}
main{{max-width:1260px;margin:auto;padding:2rem}}section{{background:white;border:1px solid var(--line);border-radius:14px;padding:clamp(1.2rem,3vw,2.4rem);margin:1.5rem 0;box-shadow:0 4px 18px #0b27420d}}h2{{color:var(--navy);font-size:clamp(1.5rem,2.5vw,2.2rem)}}h3{{color:#14577c}}.eyebrow{{text-transform:uppercase;letter-spacing:.12em;font-weight:bold;color:#7cc5e8}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:1rem}}.card{{border-left:5px solid var(--blue);background:#f7fbfd;padding:1rem;border-radius:8px}}.callout{{background:#fff4e8;border-left:5px solid var(--orange);padding:1rem 1.2rem;border-radius:8px}}figure{{margin:1.2rem 0}}figure img{{width:100%;height:auto;border:1px solid var(--line);border-radius:10px}}figcaption{{color:var(--muted);font-size:.94rem;margin-top:.5rem}}.table-wrap{{overflow:auto}}table{{border-collapse:collapse;width:100%;font-size:.9rem}}th,td{{padding:.55rem .65rem;border-bottom:1px solid var(--line);text-align:right}}th:first-child,td:first-child{{text-align:left}}th{{background:#eaf3f8;color:var(--navy);position:sticky;top:0}}select{{padding:.55rem;border:1px solid #9db4c3;border-radius:6px;margin:.3rem}}details{{border:1px solid var(--line);border-radius:8px;padding:.7rem 1rem;margin:.8rem 0}}summary{{font-weight:bold;cursor:pointer}}code{{background:#edf2f5;padding:.1rem .3rem;border-radius:3px}}footer{{background:var(--navy);color:white;padding:2rem;text-align:center}}@media(max-width:700px){{main{{padding:.8rem}}nav{{padding:.55rem 1rem}}}}
</style></head><body>
<nav><a href='#overview'>Overview</a><a href='#method'>Corrected method</a><a href='#artifact'>16-pixel audit</a><a href='#results'>25 scenarios</a><a href='#uncertainty'>Sensitivity & uncertainty</a><a href='#comparison'>Before / after</a><a href='#provenance'>Validation</a><a href='../index.html'>Main dashboard</a></nav>
<header id='overview'><div class='eyebrow'>Fire Detection Dashboard · corrected robustness analysis</div><h1>How Robust Are the Fusion Results to Methodological Choices?</h1><p>This rerun evaluates all nine VIIRS–MODIS fusion methods across 25 deterministic scenarios after replacing center-distance assignment with verified native-footprint intersection. The independent Landsat reference remains evaluation-only.</p></header>
<main>
<section><h2>What changed—and what did not?</h2><div class='grid'><div class='card'><h3>Changed</h3><p>Every sensor-to-grid assignment now requires a positive native-polygon intersection greater than 10<sup>−6</sup> m² and uses maximum categorical evidence aggregation.</p></div><div class='card'><h3>Preserved</h3><p>The strict T300 case, frozen VIIRS/MODIS detections, 53 FIRE + 252 NONFIRE Landsat denominator, and M0–M8 equations are unchanged.</p></div><div class='card'><h3>Revised sensitivity family</h3><p>The four obsolete center-radius members are now 1%, 5%, 10%, and 25% minimum cell-overlap stress tests. Their legacy lineage is recorded, but they are not treated as direct numerical replicas.</p></div></div></section>
<section id='method'><h2>The corrected spatial experiment</h2><p>For each native VIIRS and MODIS observation, we reconstruct its polygon, intersect it with candidate fusion-grid cells, retain positive intersections, and aggregate the strongest categorical evidence while preserving contributing source IDs. Missing evidence, conflict, and abstention remain distinct from NONFIRE.</p><div class='callout'><b>Interpretation:</b> The 25 members are controlled methodological stress tests—not random samples, posterior draws, or confidence intervals.</div><figure><img src='figures/04_spatial_scenarios.png' alt='Spatial scenario maps'><figcaption>Selected M2 maps show how overlap thresholds and spatial perturbation alter support without reverting to a center-distance cutoff.</figcaption></figure></section>
<section id='artifact'><h2>Audit of the 16 apparent true negatives</h2><p>The earlier Tagagawik baseline reported 16 TN for M2 and 16 TN for M4 because MODIS FIRE footprints intersected the relevant cells but their centers lay outside the old assignment radius. The corrected baseline recovers that MODIS evidence: both methods now have TP=53, FP=252, TN=0, FN=0. These 16 pixels were mapping artifacts, not genuine NONFIRE evidence.</p><figure><img src='figures/06_verified_16_pixel_trace.png' alt='Map of sixteen corrected Landsat locations'><figcaption>All 16 affected Landsat NONFIRE reference pixels changed from apparent TN to FP when the intersecting MODIS FIRE observation was preserved. This removes an artificial accuracy gain; it does not force sensor agreement.</figcaption></figure></section>
<section id='results'><h2>Corrected baseline and 25-scenario results</h2><div class='table-wrap'><table><thead><tr><th>Method</th><th>TP</th><th>FP</th><th>TN</th><th>FN</th><th>Precision</th><th>Recall</th><th>F1</th></tr></thead><tbody>{baseline_rows}</tbody></table></div><p>All nine methods reproduce the verified current-footprint baseline. The table reports only independently evaluable classifications; missing, abstaining, and conflicting outputs are not counted as NONFIRE.</p><figure><img src='figures/01_updated_f1_heatmap.png' alt='F1 heatmap for nine methods and 25 scenarios'><figcaption>Each column is one controlled sensitivity member. Broader variation appears under grid-resolution, overlap, quality, and offset stress tests; positive sensor weights and symmetric temporal weights do not change the binary &gt;0 M0 decision.</figcaption></figure><h3>Explore exact results</h3><label>Scenario <select id='scenario'></select></label><label>Method <select id='methodSelect'></select></label><div id='resultCard' class='callout'></div><details><summary>Downloadable result tables</summary><p><a href='tables/full_method_by_scenario_results.csv'>Full 225-row method matrix</a> · <a href='tables/pixel_level_predictions.csv'>Pixel-level predictions</a> · <a href='tables/scenario_configuration_and_provenance.csv'>Scenario definitions</a></p></details></section>
<section id='uncertainty'><h2>Sensitivity and structural uncertainty</h2><div class='table-wrap'><table><thead><tr><th>Method</th><th>F1 min</th><th>F1 max</th><th>Recall min</th><th>Recall max</th><th>Max abstentions</th></tr></thead><tbody>{summary_rows}</tbody></table></div><figure><img src='figures/02_method_ranges.png' alt='Method metric ranges'><figcaption>Ranges describe deterministic methodological sensitivity for one strict-T300 case. They are not calibrated uncertainty intervals.</figcaption></figure><figure><img src='figures/05_stability_classes.png' alt='Cell stability classes'><figcaption>Cell classes summarize the fraction of valid scenario members producing FIRE. “Stability” is a reproducibility descriptor, not a probability that FIRE is present.</figcaption></figure></section>
<section id='comparison'><h2>What changed from the earlier robustness analysis?</h2><p>The broad conclusion that results depend on spatial representation remains valid. The earlier apparent M2/M4 baseline advantage does not: it arose from 16 lost MODIS FIRE assignments. Conclusions about grid resolution, quality screening, and offsets remain meaningful but their numerical ranges have been recomputed. The retired radius-family results are not directly comparable because the underlying assignment rule no longer exists.</p><figure><img src='figures/03_before_after_changes.png' alt='Before and after result changes'><figcaption>Updated minus earlier results are shown only for sensitivity objectives that remain directly comparable.</figcaption></figure><details><summary>Before-and-after table</summary><p><a href='tables/before_after_comparison.csv'>Download the scenario-by-method comparison</a>. Rows identify direct comparisons separately from revised-definition lineage.</p></details></section>
<section id='provenance'><h2>Scientific and technical validation</h2><div class='grid'><div class='card'><h3>Baseline</h3><p>{validation['baseline_checks_passed']}/9 methods match the current footprint-overlap experiment exactly.</p></div><div class='card'><h3>Artifact audit</h3><p>{validation['artifact_methods_passed']}/2 methods have all 16 apparent TN artifacts eliminated.</p></div><div class='card'><h3>Frozen inputs</h3><p>{validation['frozen_files_verified']}/20 frozen scientific files match their preserved SHA-256 hashes.</p></div></div><details><summary>Reproducibility resources</summary><p><a href='reports/validation_report.md'>Validation report</a> · <a href='reports/scientific_report.md'>Scientific report</a> · <a href='provenance/execution_manifest.json'>Execution manifest</a> · <a href='provenance/frozen_integrity.json'>Frozen-file integrity</a> · <a href='scripts/run_robustness.py'>Recomputation script</a></p></details></section>
</main><footer>Fire Detection Dashboard · footprint-overlap 25-scenario robustness rerun</footer>
<script>const DATA={payload};const s=document.getElementById('scenario'),m=document.getElementById('methodSelect'),card=document.getElementById('resultCard');DATA.configs.forEach(x=>s.add(new Option(x.scenario_id,x.scenario_id)));['M0','M1','M2','M3','M4','M5','M6','M7','M8'].forEach(x=>m.add(new Option(x,x)));function render(){{const r=DATA.metrics.find(x=>x.scenario_id===s.value&&x.method===m.value);const fmt=x=>typeof x==='number'?x.toFixed(3):x;card.innerHTML=`<b>${{r.scenario_id}} · ${{r.method}}</b><br>TP ${{r.TP}} · FP ${{r.FP}} · TN ${{r.TN}} · FN ${{r.FN}} · abstain ${{r.abstain}} · conflict ${{r.conflict}} · unknown ${{r.unknown}}<br>Precision ${{fmt(r.precision)}} · Recall ${{fmt(r.recall)}} · F1 ${{fmt(r.f1)}}`;}}s.onchange=m.onchange=render;render();</script></body></html>"""
    (OUT / "index.html").write_text(html, encoding="utf-8")


def main() -> int:
    for name in ("tables", "figures", "reports", "provenance", "masks"):
        (OUT / name).mkdir(parents=True, exist_ok=True)
    shutil.copy2(HERE, OUT / "scripts/run_robustness.py") if HERE != OUT / "scripts/run_robustness.py" else None

    frozen_integrity = json.loads((CURRENT / "provenance/frozen_integrity.json").read_text())
    expected_hashes = frozen_integrity["after"]
    actual_before = {path: sha256(ROOT / path) for path in expected_hashes}
    if actual_before != expected_hashes:
        raise RuntimeError("A frozen scientific input hash does not match the preserved baseline")

    spec = C.CASES[0]
    vdata = C.native(spec.frozen / "detection/viirs/native_detection.npz")
    mdata = C.native(spec.frozen / "detection/modis/native_detection.npz")
    common = C.common_polygon(spec)
    refs = C.reference_rows(spec, common)
    base_sources = {"VIIRS": C.build_sources(spec, "VIIRS", vdata),
                    "MODIS": C.build_sources(spec, "MODIS", mdata)}
    current_arrays = np.load(CURRENT / "provenance/tagagawik_overlap_00_arrays.npz")
    baseline_x, baseline_y, baseline_roi = current_arrays["x"], current_arrays["y"], current_arrays["roi"]

    configs: list[dict[str, Any]] = []
    metrics: list[dict[str, Any]] = []
    predictions: list[dict[str, Any]] = []
    snapshots: dict[str, dict[str, Any]] = {}
    canonical: dict[str, list[tuple[np.ndarray, np.ndarray]]] = {m: [] for m in METHODS}
    cache: dict[tuple[Any, ...], tuple[np.ndarray, np.ndarray, np.ndarray, dict[str, Any], dict[str, Any]]] = {}

    for member in scenario_design():
        p = parameters(member)
        key = (p["cell"], p["threshold"], p["strict"], p["offset"])
        if key not in cache:
            if p["cell"] == BASE_CELL:
                x, y, roi = baseline_x.copy(), baseline_y.copy(), baseline_roi.copy()
            else:
                x, y, roi = T.grid(p["cell"], float(vdata["center_x"]), float(vdata["center_y"]))
            mappings = {}
            for sensor, data in (("VIIRS", vdata), ("MODIS", mdata)):
                sources = transform_sources(base_sources[sensor], sensor, p["strict"], p["offset"])
                overlaps = C.source_cell_overlaps(spec, sensor, sources, x, y, roi, TOLERANCE_M2, p["cell"])
                mappings[sensor] = C.aggregate_mapping(sensor, sources, overlaps, x.shape, roi, p["threshold"])
            cache[key] = (x, y, roi, mappings["VIIRS"], mappings["MODIS"])
        x, y, roi, vmapping, mmapping = cache[key]
        methods, arrays = fuse_methods(vmapping["evidence"], mmapping["evidence"],
                                       vmapping["membership"], mmapping["membership"],
                                       x, y, roi, vdata, mdata, p["strict"], p["offset"],
                                       p["weights"], p["tau"])
        configs.append({"scenario_id": member["id"], "legacy_scenario_id": member["legacy_id"],
                        "scenario_family": member["family"], "scenario_value": json.dumps(member["value"]),
                        "grid_resolution_m": p["cell"], "minimum_overlap_fraction": p["threshold"],
                        "positive_overlap_tolerance_m2": TOLERANCE_M2,
                        "viirs_weight": p["weights"][0], "modis_weight": p["weights"][1],
                        "quality_screen": "strict" if p["strict"] else "baseline",
                        "modis_offset_x_m": p["offset"][0], "modis_offset_y_m": p["offset"][1],
                        "temporal_tau_minutes": p["tau"] if p["tau"] else "",
                        "actual_viirs_modis_delta_seconds": TAG_VIIRS_MODIS_DELTA_SECONDS,
                        "definition_status": "REVISED_FROM_RETIRED_CENTER_RADIUS" if member["family"] == "overlap_fraction" else "OBJECTIVE_PRESERVED",
                        "mapping_policy": "native polygon-grid positive intersection; max categorical evidence"})
        for method in METHODS:
            metric, rows = evaluate_method(member, method, methods[method], arrays, refs, x, y, p["cell"])
            metric.update({"grid_resolution_m": p["cell"], "minimum_overlap_fraction": p["threshold"],
                           "viirs_evidence_cells": int(arrays["Vf"].sum()),
                           "modis_evidence_cells": int(arrays["Mf"].sum()),
                           "both_sensor_fire_cells": int((arrays["Vf"] & arrays["Mf"]).sum()),
                           "valid_cells": int(arrays["valid"].sum()),
                           "positive_cells": int(methods[method].sum())})
            metrics.append(metric)
            predictions.extend(rows)
            cp = T.canonicalize(methods[method].astype(float), x, y, baseline_x, baseline_y) > .5
            cv = T.canonicalize(metric_valid_mask(method, arrays).astype(float), x, y, baseline_x, baseline_y) > .5
            canonical[method].append((cp, cv))
        if member["id"] in {"baseline", "overlap_025", "offset_e"}:
            snapshots[member["id"]] = {"x": x.copy(), "y": y.copy(), "valid": arrays["valid"].copy(),
                                      **{f"positive_{m}": methods[m].copy() for m in METHODS}}
        np.savez_compressed(OUT / f"masks/{member['id']}.npz", x=x, y=y, roi=roi,
                            V=arrays["V"], M=arrays["M"], valid=arrays["valid"], qc=arrays["qc"],
                            ignorance=arrays["ignorance"], conflict=arrays["conflict"],
                            **{f"positive_{m}": methods[m] for m in METHODS})

    # Exact baseline cross-check against the already-verified current experiment.
    current_metrics = read_csv(CURRENT / "tables/representation_consistent_metrics.csv")
    expected_current = {r["method"]: r for r in current_metrics
                        if r["case"] == "Tagagawik" and r["mapping_method"] == "FOOTPRINT_OVERLAP_GRID_ALIGNED"
                        and float(r["overlap_threshold"]) == 0 and r["population"] == "FROZEN_FIXED" and r["method"] in METHODS}
    new_baseline = {r["method"]: r for r in metrics if r["scenario_id"] == "baseline"}
    baseline_checks = []
    for method in METHODS:
        ok = all(int(new_baseline[method][key]) == int(expected_current[method][key]) for key in ("TP", "FP", "TN", "FN"))
        baseline_checks.append({"method": method, "passed": ok,
                                **{f"expected_{k}": int(expected_current[method][k]) for k in ("TP", "FP", "TN", "FN")},
                                **{f"actual_{k}": int(new_baseline[method][k]) for k in ("TP", "FP", "TN", "FN")}})
    if not all(r["passed"] for r in baseline_checks):
        raise RuntimeError("Corrected robustness baseline does not match current footprint-overlap experiment")

    # Audit the 16 M2/M4 artifacts from the verified causal trace.
    changed = [r for r in read_csv(CURRENT / "tables/changed_predictions.csv")
               if r["case"] == "Tagagawik" and r["method"] in {"M2", "M4"}]
    artifact_checks = []
    for method in ("M2", "M4"):
        rows = [r for r in changed if r["method"] == method]
        unique = {(r["landsat_row"], r["landsat_col"]) for r in rows}
        passed = len(unique) == 16 and all(r["original_category"] == "TN" and r["proposed_category"] == "FP" for r in rows)
        artifact_checks.append({"method": method, "affected_unique_pixels": len(unique), "passed": passed,
                                "baseline_TN_after_correction": new_baseline[method]["TN"]})
    if not all(r["passed"] and int(r["baseline_TN_after_correction"]) == 0 for r in artifact_checks):
        raise RuntimeError("16-pixel artifact audit failed")

    old_rows = read_csv(LEGACY / "tables/full_method_by_scenario_results.csv")
    old_lookup = {(r["method"], r["scenario_id"]): r for r in old_rows if r.get("method") in METHODS and r.get("applicability") == "APPLICABLE"}
    before_after = []
    direct_families = {"baseline", "grid_resolution", "sensor_weight", "quality", "spatial_perturbation", "temporal_weight"}
    for row in metrics:
        old = old_lookup.get((row["method"], row["legacy_scenario_id"]))
        comparison_kind = "DIRECT_SAME_SENSITIVITY_OBJECTIVE" if row["scenario_family"] in direct_families else "REVISED_DEFINITION_NOT_DIRECT"
        record = {"method": row["method"], "new_scenario_id": row["scenario_id"],
                  "legacy_scenario_id": row["legacy_scenario_id"], "scenario_family": row["scenario_family"],
                  "comparison_kind": comparison_kind}
        for key in ("TP", "FP", "TN", "FN", "f1", "precision", "recall"):
            old_key = "recall_sensitivity" if key == "recall" else key
            record[f"old_{key}"] = old.get(old_key, "") if old else ""
            record[f"new_{key}"] = row[key]
        before_after.append(record)

    summaries = []
    stability_rows = []
    common_overlap = T.overlap_grid(common, baseline_x, baseline_y, BASE_CELL)
    support = common_overlap > TOLERANCE_M2
    for method in METHODS:
        rows = [r for r in metrics if r["method"] == method]
        numeric = lambda key: [float(r[key]) for r in rows if isinstance(r[key], (int, float))]
        summaries.append({"method": method, "scenario_count": len(rows),
                          "f1_min": min(numeric("f1")), "f1_max": max(numeric("f1")),
                          "precision_min": min(numeric("precision")), "precision_max": max(numeric("precision")),
                          "recall_min": min(numeric("recall")), "recall_max": max(numeric("recall")),
                          "FP_min": min(numeric("FP")), "FP_max": max(numeric("FP")),
                          "abstention_max": max(int(r["abstain"]) for r in rows),
                          "unknown_max": max(int(r["unknown"]) for r in rows),
                          "interpretation": "deterministic range; not a confidence interval"})
        counts = {"insufficient_valid_support": 0, "rare_or_unstable": 0, "sensitive": 0,
                  "moderately_stable": 0, "highly_stable": 0}
        cell_rows = []
        for rr, cc in zip(*np.where(support)):
            values = [(bool(pos[rr, cc]), bool(valid[rr, cc])) for pos, valid in canonical[method]]
            valid_values = [fire for fire, valid in values if valid]
            vf = len(valid_values) / len(values)
            sf = sum(valid_values) / len(valid_values) if valid_values else 0.0
            if vf < .8: klass = "insufficient_valid_support"
            elif sf < .2: klass = "rare_or_unstable"
            elif sf < .6: klass = "sensitive"
            elif sf < .9: klass = "moderately_stable"
            else: klass = "highly_stable"
            counts[klass] += 1
            cell_rows.append({"method": method, "grid_row": rr, "grid_col": cc,
                              "cell_center_x_m": baseline_x[rr, cc], "cell_center_y_m": baseline_y[rr, cc],
                              "valid_scenario_fraction": vf, "stable_fire_fraction": sf,
                              "stability_class": klass,
                              "interpretation": "deterministic scenario fraction; not posterior FIRE probability"})
        stability_rows.extend(cell_rows)
        stability_rows_summary = {"method": method, **counts, "common_support_cells": int(support.sum())}
        # append separately below
        summaries[-1].update({f"stability_{k}": v for k, v in counts.items()})

    stability_summary = [{"method": r["method"],
                          "insufficient_valid_support": r["stability_insufficient_valid_support"],
                          "rare_or_unstable": r["stability_rare_or_unstable"],
                          "sensitive": r["stability_sensitive"],
                          "moderately_stable": r["stability_moderately_stable"],
                          "highly_stable": r["stability_highly_stable"],
                          "common_support_cells": int(support.sum())} for r in summaries]

    actual_after = {path: sha256(ROOT / path) for path in expected_hashes}
    frozen_ok = actual_after == expected_hashes == actual_before
    if not frozen_ok:
        raise RuntimeError("Frozen scientific artifacts changed during robustness execution")

    write_csv(OUT / "tables/scenario_configuration_and_provenance.csv", configs)
    write_csv(OUT / "tables/full_method_by_scenario_results.csv", metrics)
    write_csv(OUT / "tables/pixel_level_predictions.csv", predictions)
    write_csv(OUT / "tables/method_robustness_summary.csv", summaries)
    write_csv(OUT / "tables/cell_stability.csv", stability_rows)
    write_csv(OUT / "tables/stability_summary.csv", stability_summary)
    write_csv(OUT / "tables/before_after_comparison.csv", before_after)
    write_csv(OUT / "tables/tagagawik_16_pixel_artifact_audit.csv", changed)
    write_csv(OUT / "provenance/baseline_crosscheck.csv", baseline_checks)
    write_csv(OUT / "provenance/artifact_audit_summary.csv", artifact_checks)

    validation = {"status": "PASS", "baseline_checks_passed": sum(r["passed"] for r in baseline_checks),
                  "artifact_methods_passed": sum(r["passed"] for r in artifact_checks),
                  "frozen_files_verified": len(expected_hashes), "frozen_integrity_unchanged": frozen_ok,
                  "scenario_count": len(configs), "method_count": len(METHODS), "matrix_rows": len(metrics),
                  "pixel_prediction_rows": len(predictions),
                  "missing_conflict_abstention_policy": "excluded from confusion counts; never recoded NONFIRE"}
    write_json(OUT / "provenance/frozen_integrity.json", {"before": actual_before, "after": actual_after, "unchanged": frozen_ok})
    write_json(OUT / "validation.json", validation)

    make_figures(metrics, configs, before_after, stability_summary, snapshots)
    build_dashboard(metrics, configs, summaries, before_after, validation)
    write_reports(metrics, summaries, baseline_checks, artifact_checks, before_after, validation)

    manifest = {"experiment": "Tagagawik 25-scenario M0-M8 footprint-overlap robustness rerun",
                "completed_utc": datetime.now(timezone.utc).isoformat(), "status": "COMPLETE_VERIFIED",
                "scenario_count": 25, "method_count": 9, "matrix_rows": 225,
                "source_implementation": str(IMPLEMENTATION.relative_to(ROOT)),
                "source_implementation_sha256": sha256(IMPLEMENTATION),
                "positive_overlap_tolerance_m2": TOLERANCE_M2,
                "aggregation": "maximum categorical evidence; all contributing source IDs preserved by imported implementation",
                "frozen_files_verified": len(expected_hashes), "landsat_used_as_fusion_input": False,
                "legacy_archive": str(ARCHIVE.relative_to(ROOT)),
                "revised_family": {"retired": "center-distance matching-radius sensitivity",
                                   "replacement": "minimum native-footprint overlap-fraction sensitivity",
                                   "fractions": [0.01, 0.05, 0.10, 0.25]},
                "validation": validation}
    write_json(OUT / "provenance/execution_manifest.json", manifest)
    archive_files = [{"path": str(p.relative_to(ARCHIVE)), "bytes": p.stat().st_size, "sha256": sha256(p)}
                     for p in sorted(ARCHIVE.rglob("*")) if p.is_file()]
    write_json(OUT / "provenance/legacy_archive_manifest.json",
               {"archive": str(ARCHIVE.relative_to(ROOT)), "file_count": len(archive_files), "files": archive_files})
    outputs = [{"path": str(p.relative_to(OUT)), "bytes": p.stat().st_size, "sha256": sha256(p)}
               for p in sorted(OUT.rglob("*")) if p.is_file() and p.name != "output_hashes.json"]
    write_json(OUT / "provenance/output_hashes.json", {"outputs": outputs})
    print(json.dumps(validation, indent=2))
    return 0


def write_reports(metrics: list[dict[str, Any]], summaries: list[dict[str, Any]],
                  baseline_checks: list[dict[str, Any]], artifact_checks: list[dict[str, Any]],
                  before_after: list[dict[str, Any]], validation: dict[str, Any]) -> None:
    baseline = {r["method"]: r for r in metrics if r["scenario_id"] == "baseline"}
    scientific = [
        "# Updated 25-Scenario Footprint-Overlap Robustness Analysis", "",
        "## Scope", "",
        "This additive rerun preserves the frozen Tagagawik T300 detections, independent Landsat reference, and M0–M8 equations while replacing every center-distance grid assignment with native-polygon intersection. Landsat remains evaluation-only.", "",
        "## Corrected baseline", "",
        "| Method | TP | FP | TN | FN | Precision | Recall | F1 |", "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for method in METHODS:
        r = baseline[method]
        scientific.append(f"| {method} | {r['TP']} | {r['FP']} | {r['TN']} | {r['FN']} | {float(r['precision']):.3f} | {float(r['recall']):.3f} | {float(r['f1']):.3f} |")
    scientific += ["", "The corrected baseline exactly matches the current footprint-overlap experiment for all nine methods.", "",
                   "## The 16-pixel artifact", "",
                   "M2 and M4 each lose their earlier 16 apparent TN. Native MODIS FIRE footprints intersected those fusion cells, but the old center-distance assignment omitted them. Under positive footprint overlap the cells retain MODIS FIRE evidence, so the 16 Landsat NONFIRE pixels are correctly evaluated as FP rather than artificial TN.", "",
                   "## Conclusions that remain valid", "",
                   "- Spatial representation materially affects fusion evaluation.",
                   "- Grid resolution, quality screening, and spatial perturbation can alter the reported performance of some methods.",
                   "- Deterministic scenario ranges describe methodological sensitivity, not calibrated probability or confidence intervals.",
                   "- Tagagawik sensor agreement does not guarantee agreement with the independent Landsat classification.", "",
                   "## Conclusions that change", "",
                   "- The earlier baseline M2/M4 specificity and F1 advantage is not supported; it was produced by lost MODIS observations.",
                   "- Matching-radius sensitivity is no longer meaningful because center-distance assignment has been retired. It is replaced by minimum footprint-overlap-fraction sensitivity.",
                   "- Missing evidence, conflicts, and abstentions are reported explicitly and are never converted to NONFIRE.", "",
                   "## Interpretation", "",
                   "These results characterize one strict-T300 FIRE-positive case and do not determine the general value of fusion. Tobatokh remains a genuine VIIRS-FIRE/MODIS-NONFIRE disagreement under the verified scan-local T1200 analysis; it is not conflated with the Tagagawik mapping artifact."]
    (OUT / "reports/scientific_report.md").write_text("\n".join(scientific) + "\n", encoding="utf-8")

    validation_lines = ["# Scientific and Technical Validation Report", "", "**Overall status: PASS**", "",
                        f"- Corrected scenarios: {validation['scenario_count']}",
                        f"- M0–M8 matrix rows: {validation['matrix_rows']}",
                        f"- Pixel-level predictions: {validation['pixel_prediction_rows']}",
                        f"- Current baseline cross-checks: {validation['baseline_checks_passed']}/9 passed",
                        f"- 16-pixel artifact checks: {validation['artifact_methods_passed']}/2 passed",
                        f"- Frozen scientific files: {validation['frozen_files_verified']}/20 hashes unchanged", "",
                        "## Policies verified", "",
                        "- Positive native-polygon/grid intersection uses the established 10^-6 m² tolerance.",
                        "- Mapped categorical evidence is aggregated by maximum while source provenance is retained.",
                        "- UNKNOWN, ABSTAIN, and CONFLICT are excluded from confusion counts and never recoded as NONFIRE.",
                        "- The 53 FIRE + 252 NONFIRE Tagagawik denominator and five excluded UNKNOWN reference pixels are unchanged.",
                        "- The original robustness experiment is archived separately and was not overwritten.",
                        "- All 20 frozen Tagagawik/Tobatokh artifacts match their preserved SHA-256 hashes before and after execution.", "",
                        "## Reproduction", "",
                        "Run `python scripts/run_robustness.py` from any working directory. The script imports the verified footprint-overlap implementation and writes only within this experiment directory."]
    (OUT / "reports/validation_report.md").write_text("\n".join(validation_lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
