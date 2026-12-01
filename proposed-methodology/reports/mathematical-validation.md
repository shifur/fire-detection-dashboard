# Proposed Methodology — mathematical validation

Validated UTC: `2026-12-01T14:29:35.701516+00:00`

## Exact ratios

- MODIS/Landsat nominal area: `1000² / 30² = 1111.111111111111`.
- VIIRS/Landsat nominal area: `375² / 30² = 156.250000000000`.
- MODIS/fusion-cell nominal area: `1000² / 375² = 7.111111111111`.

These are area ratios, not counts of discrete intersections.

## Shared nine-cell example

- Exact overlap weights: `[0.140625, 0.140625, 0.09375, 0.140625, 0.140625, 0.09375, 0.09375, 0.09375, 0.0625]`.
- Weight sum: `1.000000000000`.
- Latent field: `F=(0,0,0,0,1,1,0,0,0)`.
- Observation operator: `0.140625 + 0.09375 = 0.234375000000`.
- The result is 23.4375% weighted fire-cell occupancy, not physical burning fraction or detection probability.

## Geometry interaction

- Exhaustively tested every integer x/y offset from 0 to 374 m: `140,625` positions.
- Positive-intersection cell counts observed: `[9, 12, 16]`.
- Every configuration conserves the 1,000,000 m² footprint area within floating-point tolerance.
- Default 20 m / 20 m alignment intersects exactly 9 cells.

## Bayesian calculator

- Joint Bernoulli probabilities are constructed within the Fréchet bounds.
- Tested `10,125` parameter combinations/random draws.
- Every four-state table is nonnegative and sums to one within tolerance.
- Dependence = 0 recovers independent marginals.
- Posterior probabilities remain within [0,1] whenever the evidence has positive probability.
- Default hypothetical joint posterior: `0.826734979041`.

## Pseudoreplication example

- Prior: Beta(1,1).
- One positive observation: Beta(2,1), mean `2/3`, 95% interval `[0.158114, 0.987421]`.
- Same observation incorrectly repeated nine times: Beta(10,1), mean `10/11`, 95% interval `[0.691503, 0.997471]`.

The example is analytically consistent but is not the proposed spatial fire likelihood.
