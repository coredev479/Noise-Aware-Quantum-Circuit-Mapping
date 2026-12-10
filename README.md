# An Empirical Study of Cumulative Two-Qubit Error Exposure for Quantum Circuit Mapping

This repository contains the code, experimental notebooks, selected datasets, and analysis outputs for an empirical study of mapping selection under heterogeneous synthetic two-qubit gate noise.

**This is an empirical evaluation, not a newly proposed quantum mapping algorithm.** The study compares predefined candidate-mapping selection rules and measures their outcomes under a controlled simulator model.

## Research question

How does heterogeneity in physical two-qubit edge error rates affect the relative performance of cumulative two-qubit error-exposure-aware selection compared with routing-cost and mean-error objectives?

## What is included

- `src/`: benchmark core, 8-qubit topology definitions, and workload generators.
- `notebooks/`: experimental and analysis notebooks (12–25). Notebooks 24 and 25 contain the final reconciliation and CV trend/cost–benefit analyses.
- `data/development/`: 43,200-row development CV-sweep candidate dataset.
- `data/heldout/`: 43,200-row held-out candidate dataset.
- `data/summaries/`: selected canonical cluster-bootstrap tables and a clearly labelled earlier exploratory summary.
- `results/figures/`: selected analysis figures.
- `docs/`: methodology, interpretation, and limitations.

## Experimental design

Each final CV-sweep dataset contains 43,200 candidate rows grouped into 8,640 mapping decisions, with five predefined candidate mappings per decision. The benchmark covers 12 circuit workloads, four 8-qubit coupling topologies (`line_8`, `ring_8`, `grid_2x4`, and `star_8`), nine target two-qubit edge-error coefficient-of-variation (CV) levels from 0.0 to 0.8, and 20 hardware profiles per topology/CV condition.

The synthetic noise model includes one-qubit depolarizing errors, edge-specific two-qubit depolarizing errors, and symmetric readout bit-flip errors. The study uses Qiskit Aer simulation, 10,000 shots per candidate execution, and a fixed transpilation configuration described in `docs/methodology.md`.

## Selection rules

| Strategy | Selection rule |
|---|---|
| `routing_lex_uid` | Minimize `extra_cx`, then `mapping_uid` |
| `mean_2q_error_only` | Minimize `mean_2q_error`, then `mapping_uid` |
| `min_cx_mean_error` | Minimize `extra_cx`, then `mean_2q_error`, then `mapping_uid` |
| `exposure_aware` | Minimize `total_2q_exposure`, then `mapping_uid` |

`mean_2q_error_only` and `min_cx_mean_error` are distinct baselines. Observed success probability is an outcome, never a selection feature.

## Headline results

Success gains are percentage points (pp), with 95% cluster-bootstrap intervals.

| Exposure-aware minus baseline | Development | Held-out |
|---|---:|---:|
| Routing-only | +0.935 pp (0.771 to 1.109) | +1.022 pp (0.819 to 1.236) |
| Mean-error-only | +0.532 pp (0.423 to 0.648) | +0.615 pp (0.496 to 0.741) |
| Minimum-CX-then-error | +0.047 pp (0.024 to 0.074) | +0.045 pp (0.025 to 0.069) |

The exposure-aware advantage over routing-only selection increased with target edge-error heterogeneity. The fitted descriptive slope was +2.361 pp per CV unit in development (95% CI 1.935 to 2.816) and +2.596 pp/CV in held-out data (2.098 to 3.125). The slope versus `min_cx_mean_error` was smaller: +0.177 pp/CV (0.102 to 0.265) and +0.182 pp/CV (0.109 to 0.264), respectively. These are descriptive trends on the tested CV grid, not universal laws or causal claims.

Against the stronger minimum-CX-first baseline, the mean success gain is small and selected mappings agree on approximately 97.5% of decisions. This limitation is reported alongside the gains.

## Reproducing the analysis

1. Create a Python environment and install `requirements.txt`.
2. Open the notebooks in order, starting with Notebook 12 for the benchmark pipeline.
3. For final post-processing notebooks 24 and 25, point the `DATASET_CANDIDATES` / `INPUT_CANDIDATES` lists to `data/development/` and `data/heldout/` as needed.
4. Run Notebook 24 to recompute the frozen selection rules, paired contrasts, and seed audit; run Notebook 25 for CV trends and decision-level cost–benefit analysis.

The final notebooks are post-processing workflows and do not rerun the quantum simulations. Full simulation reproduction may require configuration/path adjustments. This packaging step did not freshly execute the full pipeline; committed outputs are retained results from the supplied notebooks.

## Limitations

- All hardware profiles are synthetic; no physical processor or public calibration snapshot was evaluated.
- The noise model excludes T1/T2 relaxation, crosstalk, coherent errors, drift, and other device effects.
- The candidate set contains five predefined mappings per decision; it is not an exhaustive search.
- The benchmark uses a fixed transpiler configuration and finite workload/topology suite.
- `total_2q_exposure` is the sum of modeled physical two-qubit error rates over compiled CX operations. It is a proxy, not the exact circuit failure probability.
- `success_probability` is the fraction of measured shots in the ideal output support, not state fidelity.
- Held-out data use independently generated synthetic profiles from the same general simulator/noise-model family, not external hardware validation.
- CV-specific intervals are exploratory/pointwise and not multiplicity-adjusted.

See `docs/methodology.md` and `docs/results_and_limitations.md` before interpreting the findings.

## Citation

A paper/manuscript citation is not yet available. Do not describe this work as peer-reviewed or published unless that status changes.
