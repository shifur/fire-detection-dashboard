# Updated 25-Scenario Footprint-Overlap Robustness Analysis

## Scope

This additive rerun preserves the frozen Tagagawik T300 detections, independent Landsat reference, and M0–M8 equations while replacing every center-distance grid assignment with native-polygon intersection. Landsat remains evaluation-only.

## Corrected baseline

| Method | TP | FP | TN | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| M0 | 53 | 252 | 0 | 0 | 0.174 | 1.000 | 0.296 |
| M1 | 53 | 252 | 0 | 0 | 0.174 | 1.000 | 0.296 |
| M2 | 53 | 252 | 0 | 0 | 0.174 | 1.000 | 0.296 |
| M3 | 53 | 252 | 0 | 0 | 0.174 | 1.000 | 0.296 |
| M4 | 53 | 252 | 0 | 0 | 0.174 | 1.000 | 0.296 |
| M5 | 53 | 252 | 0 | 0 | 0.174 | 1.000 | 0.296 |
| M6 | 53 | 252 | 0 | 0 | 0.174 | 1.000 | 0.296 |
| M7 | 53 | 252 | 0 | 0 | 0.174 | 1.000 | 0.296 |
| M8 | 53 | 252 | 0 | 0 | 0.174 | 1.000 | 0.296 |

The corrected baseline exactly matches the current footprint-overlap experiment for all nine methods.

## The 16-pixel artifact

M2 and M4 each lose their earlier 16 apparent TN. Native MODIS FIRE footprints intersected those fusion cells, but the old center-distance assignment omitted them. Under positive footprint overlap the cells retain MODIS FIRE evidence, so the 16 Landsat NONFIRE pixels are correctly evaluated as FP rather than artificial TN.

## Conclusions that remain valid

- Spatial representation materially affects fusion evaluation.
- Grid resolution, quality screening, and spatial perturbation can alter the reported performance of some methods.
- Deterministic scenario ranges describe methodological sensitivity, not calibrated probability or confidence intervals.
- Tagagawik sensor agreement does not guarantee agreement with the independent Landsat classification.

## Conclusions that change

- The earlier baseline M2/M4 specificity and F1 advantage is not supported; it was produced by lost MODIS observations.
- Matching-radius sensitivity is no longer meaningful because center-distance assignment has been retired. It is replaced by minimum footprint-overlap-fraction sensitivity.
- Missing evidence, conflicts, and abstentions are reported explicitly and are never converted to NONFIRE.

## Interpretation

These results characterize one strict-T300 FIRE-positive case and do not determine the general value of fusion. Tobatokh remains a genuine VIIRS-FIRE/MODIS-NONFIRE disagreement under the verified scan-local T1200 analysis; it is not conflated with the Tagagawik mapping artifact.
