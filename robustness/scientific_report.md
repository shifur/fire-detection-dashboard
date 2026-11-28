# NASA FIRE standalone storytelling scientific report

## Investigation and roles

This is a three-satellite evaluation with two-sensor fusion. VIIRS and MODIS are the only M0–M8 inputs. Landsat supplies an independent 30 m reference after predictions are frozen. Exact native footprints and scan-local times are required; scene containment alone is insufficient.

## Reference definition

FIRE is a Landsat pixel passing the frozen daytime spectral tests and the 176-day historical screen. NONFIRE is valid-clear and fails those tests. UNKNOWN cannot be defensibly classified because of QA or coverage and is excluded, not changed to NONFIRE. Tagagawik passes strict T300 with separations 113.674 s, 279.372 s and 165.698 s. Its 237,911.798 m² common footprint intersects 53 FIRE, 252 NONFIRE and 5 UNKNOWN pixels; the common denominator is 305.

## Frozen methods

M0 is the valid-denominator mean with FIRE at score >0. M1 is hard OR. M2 is hard AND. M3 retains source provenance while using OR. M4 assigns unusable/neither/VIIRS/MODIS/both/conflict/abstain classes and calls classes 2–5 FIRE. M5 requires union evidence and spatial relation R≥0.25, where R is the geometric mean of 750 m Gaussian distance relations. M6 uses route, view and relation weights and FIRE at adaptive score >0. M7 maps contextual sigmoid memberships and uses μ≥0.5. M8 combines FIRE/NONFIRE/ignorance masses by Dempster and uses Bel(F)≥0.5. Full equations, examples, missingness semantics and tradeoffs appear in Chapter 3. Source hash: `2ccb1a0a8ecedba1c6dde334040756ee2bd4d638c98005b2fefc86cdef08dcf0`; config hash: `3a56f60c6c0b88915c0a0fb9ea0a7e19efb8851278656070300cb184ba3cea5d`.

## Tagagawik result

VIIRS has 13 native candidates; MODIS has 3. Each selected common-support native footprint is FIRE-positive, so both individual baselines predict all 305 evaluable Landsat pixels FIRE: TP53, FP252, TN0, FN0, precision .174, recall 1.0, specificity 0 and F1 .296. The 53 TP are spatially neighboring 30 m pixels in one event, not independent fires. Recall 1.0 is weak discrimination here because the rules predict everything FIRE.

M2 and M4 retain TP53/FN0 while changing 16 FP to TN: FP236, TN16, accuracy .226, precision .183, specificity .063 and F1 .310. All other M0–M8 methods reproduce the individual baseline counts. Those calculations remain frozen, but exact tracing changes their interpretation: all 16 apparent TN have native MODIS FIRE support whose observation center falls outside the grid mapping radius. M2/M4 convert the mapped missing FIRE flag to method-negative. The 16 TN therefore are not scientifically justified as additional fusion selectivity.

## Sensitivity reconciliation

There is no numerical discrepancy. M2/M4 TN16 belongs to the baseline method comparison. The 25 frozen scenarios apply only to the M0-style normalized score >0; they do not rerun M2/M4 or define an M1–M8 × scenario cross-product. Twenty-four scenarios reproduce M0: TP53, FP252, TN0, FN0. Only grid_750 changes: TP45, FP246, TN6, FN8, precision .154639, recall .849057, specificity .023810 and F1 .261628. Thus the scenario TN range 0–6 does not bound M2/M4. Scenario frequency is methodological stability, not calibrated P(FIRE).

## Comparative uncertainty

VIIRS and MODIS both overextend FIRE because coarse native footprints mix the confirmed FIRE core with fine Landsat NONFIRE terrain. VIIRS ordinary validity is 4,667/4,668 ROI observations; MODIS 613/626; Landsat common coverage is 97.42%. T300 controls large temporal mismatch but not subpixel mixing, registration, contextual-background effects or evidence-grid representation. The grid_750 result shows representation can trade six extra TN for eight FN.

## Five cases and conclusion

Dulbatna is a completed strict-T300 NONFIRE control with FP0/TN297 for both sensors and all methods. Moran is strict-T300 NONFIRE but did not trigger fusion. Mud remains UNRESOLVED. Tobatokh is an exploratory T1200 FIRE case with a ~15 min MODIS mismatch and shared n=14, so counts are descriptive only. Its 13 M2 false negatives are not the Tagagawik artifact: all have finite mapped VIIRS FIRE (center distance 88.091 m within 265.165 m) and finite mapped MODIS NONFIRE (552.146 m within 707.107 m), while the nearest MODIS FIRE center is 2,615.416 m away. Exact-native and same-grid baselines have identical confusion counts. One additional classified edge pixel loses both inputs to the radius test and is correctly excluded from the shared denominator.

The defensible conclusion is that Tagagawik’s numerical gain is a representation artifact, while Tobatokh’s numerical deterioration is genuine asynchronous sensor-state disagreement. Fusion’s demonstrated value is explicit provenance, validity, conflict and abstention—not a verified accuracy improvement. More independently selected strict-T300 FIRE and NONFIRE events with representation-aligned baselines are required before claiming general fusion superiority.
