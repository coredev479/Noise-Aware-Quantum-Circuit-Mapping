# Results and interpretation

## Final overall results

The final frozen four-strategy reconciliation (Notebook 24) reports the following exposure-aware paired gains in success probability:

| Baseline | Development gain (pp) | Held-out gain (pp) |
|---|---:|---:|
| Routing-only | +0.934992 | +1.021509 |
| Mean-error-only | +0.532367 | +0.614718 |
| Minimum-CX-then-error | +0.046981 | +0.045434 |

For the two comparisons also summarized in the canonical bootstrap CSVs, the 95% CIs are:

- Development vs routing-only: [0.771, 1.109] pp.
- Held-out vs routing-only: [0.819, 1.236] pp.
- Development vs minimum-CX-then-error: [0.024, 0.074] pp.
- Held-out vs minimum-CX-then-error: [0.025, 0.069] pp.

Notebook 24's full canonical output also reports mean-error-only comparisons: development CI [0.423, 0.648] pp and held-out CI [0.496, 0.741] pp.

## Heterogeneity trend

Notebook 25 estimates slopes of exposure-aware success gain versus target two-qubit edge-error CV:

| Baseline | Development slope (95% CI) | Held-out slope (95% CI) |
|---|---:|---:|
| Routing-only | +2.361 (1.935, 2.816) | +2.596 (2.098, 3.125) |
| Mean-error-only | -0.137 (-0.297, 0.032) | -0.084 (-0.235, 0.068) |
| Minimum-CX-then-error | +0.177 (0.102, 0.265) | +0.182 (0.109, 0.264) |

Units are percentage points per one unit of target CV. Interpret these as descriptive linear trends over the tested CV values, not as universal linear relationships.

## Cost–benefit nuance

Against minimum-CX-then-error, exposure-aware selection yields approximately 0.045–0.047 pp mean success gain but selects a mapping with about 0.073–0.075 more extra CX gates on average. The strategies agree on about 97.5% of decisions; most of the mean incremental gain arises from a relatively small set of decisions. This is a small but measured model-specific trade-off, not a claim of a large practical advantage.

Against routing-only, average success improves by about 0.94–1.02 pp, with a similar mean difference of about 0.07 extra CX gates. Decision-level categories show many decisions with improved success and no increase in extra CX, but those categories are still tied to the current candidate set and noise model.

## Boundaries of the evidence

1. Synthetic rather than measured device noise.
2. Five predefined candidates rather than exhaustive mapping search.
3. Fixed compilation settings and finite circuits/topologies.
4. No T1/T2, coherent noise, crosstalk, or calibration drift.
5. Success probability is an output-support metric, not state fidelity.
6. The exposure metric is an additive proxy, not exact circuit failure probability.
7. Development and held-out profiles are independent by audited seed values, but share the overall synthetic model family.
8. CV subgroup intervals are not adjusted for multiple comparisons.

The strongest supported conclusion is that cumulative two-qubit exposure selection improves simulated success over routing-only selection in this candidate set, with an advantage that increases over the tested heterogeneity range. The incremental benefit over the stronger minimum-CX-first baseline is much smaller. The project is best presented as an empirical study, not a new mapping algorithm.
