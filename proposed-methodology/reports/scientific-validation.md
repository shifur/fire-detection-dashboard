# Proposed Methodology — scientific validation

Validated UTC: `2026-12-01T14:29:35.701516+00:00`

## Status

The page separates completed deterministic evidence from proposed Bayesian research. No Bayesian posterior is presented as a project result.

## Verified implementation statements

- The current common analysis grid is regular 375 m × 375 m.
- Native-geolocation-derived VIIRS and MODIS footprint polygons are intersected with fusion-grid cells.
- The primary assignment rule is positive intersection area greater than `1e-6 m²`.
- Multiple contributors retain provenance and use maximum frozen categorical evidence; unsupported cells remain missing.
- The current headline individual-sensor metrics are footprint-overlap grid-aligned evaluations against 30 m Landsat support polygons.
- The earlier exact-native-footprint baselines are represented separately; their individual-sensor counts agree with current mapped counts in the two completed cases.
- Tagagawik current results are TP=53, FP=252, TN=0, FN=0 for VIIRS, MODIS, and M0–M8.
- Tobatokh retains finite VIIRS FIRE versus MODIS NONFIRE disagreement on the fixed 14-location comparison; timing is a plausible but unproved contributor.

## Scientific safeguards

- Landsat is used as an independent reference and never as a fusion input.
- Nominal resolution ratios are described as area ratios, not exact intersection counts.
- Overlap fractions are described as geometry, not fire probabilities.
- Mapped copies are not described as independent observations.
- M0–M8 remain deterministic baselines, not likelihood components.
- Conditional independence between VIIRS and MODIS is not assumed.
- The posterior map and calculator are explicitly hypothetical/toy demonstrations.
- UNKNOWN, missing, conflict, and abstention are not redefined as NONFIRE.

## Assumptions introduced for explanation

1. The interactive alignment tool uses an axis-aligned nominal 1,000 m square over a 375 m square grid. It does not approximate rotation.
2. The latent introductory field is binary presence/absence per computational cell.
3. The linear operator is labeled a weighted occupancy proxy, not physical burning fraction or detection probability.
4. The calculator uses one dependence value to interpolate between valid Fréchet bounds under FIRE and NONFIRE.
5. The pseudoreplication plot uses a hypothetical Beta(1,1) prior and repeated positive evidence.
6. The shared nine-cell example uses F=(0,0,0,0,1,1,0,0,0) and a nominal axis-aligned MODIS footprint.
7. Conceptual posterior-map colors are not fitted probabilities.

## Remaining scientific questions

- Which footprint-aware likelihood is identifiable from the labelled subset?
- How should spatial dependence and event-level variability be represented?
- Which sensor-dependence model is scientifically adequate?
- How should temporal transitions be modelled without asserting unobserved fire evolution?
- What prior spatial structure is defensible and testable?
- How many independent events are required for calibration and held-out evaluation?
