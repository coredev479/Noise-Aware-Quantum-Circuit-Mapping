# Noise-Aware Quantum Circuit Mapping: An Empirical Study

I built this project to study a fairly specific question: when two-qubit gate errors differ across a device's couplings, does choosing a circuit mapping by its cumulative two-qubit error exposure help more than choosing it by routing cost or average gate error?

This is a simulation study, not a new routing algorithm. I compare four rules for choosing among five predefined candidate mappings for each circuit and hardware profile. All hardware-error profiles in this repository are synthetic.

## Main result

![Held-out results](results/24_final_reconciliation/heldout_success_gain_by_cv.png)

On the independently generated held-out profiles, exposure-aware selection improved the measured success probability by **1.02 percentage points** over routing-only selection. The gain over the stronger minimum-CX-first rule was much smaller: about **0.045 percentage points**. That difference matters when interpreting the result; the study does not show that exposure-aware selection is clearly better than every baseline.

## What I tested

The final experiment covers:

- 12 quantum circuit workloads.
- Four 8-qubit coupling graphs: line, ring, 2-by-4 grid, and star.
- Nine target levels of two-qubit edge-error heterogeneity, from CV 0.0 to 0.8.
- 20 independently generated hardware profiles for each topology/CV condition.
- Five candidate mappings for each circuit and profile.
- 10,000 measurement shots per candidate execution.

The development and held-out datasets each contain 43,200 candidate rows, grouped into 8,640 mapping decisions.

The noise model includes one-qubit depolarizing errors, edge-specific two-qubit depolarizing errors on CX gates, and symmetric readout bit-flip errors. Transpilation uses the H/X/CX basis, optimization level 0, basic routing, and transpiler seed 12345.

## Mapping-selection rules

I compare the following four rules. Each one selects a mapping using its stated cost; the simulated success probability is measured afterwards and is not used to choose the mapping.

| Rule | How the candidate is selected |
|---|---|
| Routing-only (`routing_lex_uid`) | Lowest additional CX count; mapping ID breaks ties |
| Mean-error-only (`mean_2q_error_only`) | Lowest mean two-qubit error; mapping ID breaks ties |
| Minimum-CX-first (`min_cx_mean_error`) | Lowest additional CX count, then lowest mean two-qubit error |
| Exposure-aware (`exposure_aware`) | Lowest cumulative two-qubit error exposure; mapping ID breaks ties |

## Results

Exposure-aware minus baseline success probability (percentage points):

| Baseline | Development | Held-out |
|---|---:|---:|
| Routing-only | +0.935 | +1.022 |
| Mean-error-only | +0.532 | +0.615 |
| Minimum-CX-first | +0.047 | +0.045 |

For the routing-only comparison, the 95% cluster-bootstrap confidence interval is [0.771, 1.109] pp on the development set and [0.819, 1.236] pp on the held-out set.

The improvement over routing-only grows across the heterogeneity range tested. Against minimum-CX-first, the average gain is small and comes with a modest increase in additional CX gates. The detailed comparisons and cost analysis are in [the results and limitations notes](docs/results_and_limitations.md), with the final trend plots in [results/25_cv_trend_cost_benefit](results/25_cv_trend_cost_benefit/).

## My contribution

I worked on the benchmark design and implementation, ran the noisy-circuit experiments, and compared the mapping-selection rules. I also carried out the paired statistical analysis, checked the held-out profiles and candidate-selection behaviour, and documented where the results do and do not support a strong conclusion.

## Repository guide

- [`src/`](src/): benchmark code, topology definitions, and circuit workloads.
- [`notebooks/`](notebooks/): experiment notebooks and analysis. Notebook 16 was not part of the supplied material; the final reconciliation and trend analysis are in Notebooks 24 and 25.
- [`data/`](data/): candidate-level datasets, summary tables, audits, and bootstrap outputs.
- [`results/`](results/): figures from the analysis stages.
- [`docs/`](docs/): methodology, results, and limitations.
- [`scripts/`](scripts/): helper script for rebuilding the split CSV datasets.

## Rebuilding the CSV datasets

The development and held-out CSVs are split into nine ordered parts each. Every part includes a header row, so don't concatenate the files directly. From the repository root, run:

```bash
python scripts/merge_dataset_parts.py --dataset development
python scripts/merge_dataset_parts.py --dataset heldout
```

The script checks that the headers match and writes one combined CSV for each dataset:

- `data/development/17_cv_sweep_raw_combined.csv`
- `data/heldout/19_heldout_cv_raw_combined.csv`

Each combined file should have 43,200 data rows plus its header.

## Re-running the analysis

1. Create a Python environment and install the packages in `requirements.txt`.
2. Rebuild the development and held-out CSV files using the commands above.
3. Open the notebooks in order. Notebooks 17–23 cover the corrected sweep, validation, robustness, sensitivity, and benefit–cost analysis. Notebook 24 reconciles the final strategy results, and Notebook 25 examines the trend across heterogeneity levels.
4. Some notebook cells still refer to paths from the original Windows environment. Update those paths before running them elsewhere.

A reproducibility note: the saved outputs and datasets are included, but I have not freshly rerun the complete simulation and analysis pipeline from a clean environment as part of preparing this public repository. Notebooks 24 and 25 are post-processing notebooks; they analyse saved candidate-level data and do not rerun the quantum simulations.

The final analysis notebooks record Python 3.11.0, pandas 2.3.3, and NumPy 1.26.4. The exact Qiskit and Qiskit Aer versions used for the original simulation run were not captured in the final environment manifest. I have left those dependencies unpinned rather than guess. A fresh end-to-end run should use a compatible Qiskit/Qiskit Aer pair and record the exact versions.

## How to read the metrics

- **Success probability:** the fraction of measured shots that fall within the ideal output support. This is not state fidelity.
- **Additional CX gates (`extra_cx`):** transpiled CX count minus the logical circuit's CX count. It is not a direct count of SWAP gates.
- **Cumulative two-qubit exposure (`total_2q_exposure`):** the sum of the modelled physical CX error rates over the compiled circuit. It is an additive comparison metric, not an exact circuit-failure probability.

## Limitations

The results are limited to the workloads, topologies, transpilation settings, and five candidate mappings included here. The noise profiles are synthetic; no physical processor or public calibration snapshot was tested. The model also leaves out T1/T2 relaxation, coherent errors, crosstalk, and calibration drift.

The held-out profiles use independent random seeds, but they come from the same general synthetic noise-model family as the development profiles. They are not validation on a different device or a different noise model. The CV subgroup intervals are descriptive and are not adjusted for multiple comparisons.

## Publication status

This repository describes an empirical study. No peer-reviewed publication is claimed.
