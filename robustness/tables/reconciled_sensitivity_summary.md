# Tagagawik sensitivity reconciliation

**Status: no computational discrepancy.** The reported values describe two different axes of analysis.

- The baseline method comparison applies eleven supported configurations: VIIRS, MODIS and M0–M8. M2 and M4 each produce TP=53, FP=236, TN=16 and FN=0.
- The frozen 25-member uncertainty design reruns only the normalized **M0-style score > 0** while perturbing mapping radius, grid resolution, weights, quality, MODIS offset and symmetric temporal factor. It does not rerun M2 or M4.
- Twenty-four of 25 scenarios reproduce M0 exactly: TP=53, FP=252, TN=0, FN=0.
- Only `grid_750` changes the confusion result: TP=45, FP=246, TN=6, FN=8, precision=0.154639, recall=0.849057, specificity=0.023810 and F1=0.261628.

Therefore the scenario TN range 0–6 is correct for the M0-family sensitivity experiment and does not conflict with the separate M2/M4 baseline TN=16. An M1–M8 × 25 scenario cross-product is not defined by the frozen protocol and has not been fabricated.

The complete 36-row supported-results table is `reconciled_method_by_scenario_results.csv`.
