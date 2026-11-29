# Final Publication and Scientific Validation

**Status: PASS**

## Public deployment

- Main dashboard: <https://shifur.github.io/fire-detection-dashboard/>
- Corrected robustness dashboard: <https://shifur.github.io/fire-detection-dashboard/robustness/index.html#uncertainty>
- Repository: <https://github.com/shifur/fire-detection-dashboard>
- Scientific-content commit: `5db1a6cd79babbd32304b8d92589b600b9c94230`

The GitHub Pages build completed successfully. Unauthenticated HTTP requests
returned 200 for both dashboards, and the downloaded main and robustness HTML
files matched the deployment bundle byte-for-byte by SHA-256.

## Scientific computation

- 25 corrected deterministic scenarios executed.
- M0–M8 applied in all scenarios: 225 method–scenario rows.
- 68,625 independent reference-pixel predictions recorded.
- The corrected baseline matched the current footprint-overlap experiment for
  all nine methods and for 15 saved evidence/state arrays.
- M2 and M4 each had all 16 earlier apparent TN artifacts eliminated; their
  corrected baseline is TP=53, FP=252, TN=0, FN=0.
- UNKNOWN, ABSTAIN, and CONFLICT remained outside confusion counts and were
  never recoded as NONFIRE.
- All 20 frozen Tagagawik and Tobatokh scientific artifacts retained their
  preserved SHA-256 hashes.

## Dashboard and interaction checks

The live robustness dashboard was exercised with an unauthenticated Chromium
session at 1440×1000 and 390×844. Both layouts returned HTTP 200, loaded all six
scientific figures, resolved the `#uncertainty` anchor, produced no console or
page errors, showed no horizontal page overflow, and populated the interactive
scenario/method result card. The live main dashboard contains two working links
to the corrected robustness chapter.

## Reproducibility and archive

The rerun script, independent validator, scenario tables, pixel-level results,
derived masks, figures, before/after comparison, and provenance manifests are
published with the robustness dashboard. The original center-distance analysis
is separately preserved in the controlled project workspace at
`robustness_center_distance_archive_20261128` for methodological comparison.
