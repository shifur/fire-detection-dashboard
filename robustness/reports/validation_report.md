# Scientific and Technical Validation Report

**Overall status: PASS**

- Corrected scenarios: 25
- M0–M8 matrix rows: 225
- Pixel-level predictions: 68625
- Current baseline cross-checks: 9/9 passed
- 16-pixel artifact checks: 2/2 passed
- Frozen scientific files: 20/20 hashes unchanged

## Policies verified

- Positive native-polygon/grid intersection uses the established 10^-6 m² tolerance.
- Mapped categorical evidence is aggregated by maximum while source provenance is retained.
- UNKNOWN, ABSTAIN, and CONFLICT are excluded from confusion counts and never recoded as NONFIRE.
- The 53 FIRE + 252 NONFIRE Tagagawik denominator and five excluded UNKNOWN reference pixels are unchanged.
- The original robustness experiment is archived separately and was not overwritten.
- All 20 frozen Tagagawik/Tobatokh artifacts match their preserved SHA-256 hashes before and after execution.

## Reproduction

Run `python scripts/run_robustness.py` from any working directory. The script imports the verified footprint-overlap implementation and writes only within this experiment directory.
