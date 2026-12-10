# An Empirical Study of Cumulative Two-Qubit Error Exposure for Quantum Circuit Mapping

This repository contains the source code, notebooks, datasets, figures, and statistical outputs for an empirical study of quantum-circuit mapping selection under heterogeneous synthetic two-qubit gate noise.

**Scope:** this is an empirical comparison of predefined candidate-mapping selection rules. It is not a newly proposed quantum mapping or routing algorithm.

## Research question

How does heterogeneity in physical two-qubit edge error rates affect the relative performance of cumulative two-qubit error-exposure-aware selection compared with routing-cost and mean-error objectives?

## Key finding

![Held-out results](results/24_final_reconciliation/heldout_success_gain_by_cv.png)

The exposure-aware strategy improves simulated circuit success
probability over routing-only selection on independently generated
held-out noise profiles.

## Repository layout

- `src/`: original benchmark core, topology definitions, and extended workload implementation.
- `notebooks/`: experimental, validation, sensitivity, reconciliation, and final trend-analysis notebooks (12–25; Notebook 16 was not among the supplied files).
- `data/`: raw candidate datasets (split into ordered parts), exploratory summaries, robustness tables, audit outputs, sensitivity results, and final bootstrap tables.
- `results/`: figures grouped by experimental stage; final result plots are in the Notebook 24/25 folders.
- `docs/`: methodology, result interpretation, limitations, and reproducibility details.
- `scripts/`: helper scripts, including reconstruction of split raw CSV datasets.

## Experimental design

The final CV-sweep development and held-out datasets each contain 43,200 candidate rows grouped into 8,640 mapping decisions, with five predefined candidates per decision. The benchmark covers 12 circuit workloads, four 8-qubit coupling topologies (`line_8`, `ring_8`, `grid_2x4`, and `star_8`), nine target two-qubit edge-error coefficient-of-variation (CV) levels from 0.0 to 0.8, and 20 generated hardware profiles per topology/CV condition.

The synthetic noise model includes one-qubit depolarizing errors, edge-specific two-qubit depolarizing errors, and symmetric readout bit-flip errors. The documented transpilation configuration uses H/X/CX basis gates, optimization level 0, basic routing, and transpiler seed 12345. Candidate executions use 10,000 shots.

## Mapping-selection rules

| Strategy | Selection rule |
|---|---|
| `routing_lex_uid` | Minimize `extra_cx`, then `mapping_uid` |
| `mean_2q_error_only` | Minimize `mean_2q_error`, then `mapping_uid` |
| `min_cx_mean_error` | Minimize `extra_cx`, then `mean_2q_error`, then `mapping_uid` |
| `exposure_aware` | Minimize `total_2q_exposure`, then `mapping_uid` |

The mean-error-only and minimum-CX-then-mean-error rules are distinct baselines. Observed success probability is an outcome, never a selection feature.

## Canonical headline results

Exposure-aware minus baseline success probability, measured in percentage points (pp):

| Baseline | Development | Held-out |
|---|---:|---:|
| Routing-only | +0.935 pp | +1.022 pp |
| Mean-error-only | +0.532 pp | +0.615 pp |
| Minimum-CX-then-error | +0.047 pp | +0.045 pp |

The advantage over routing-only selection increases across the tested error-heterogeneity range. The improvement over the stronger minimum-CX-first baseline is substantially smaller. See `docs/results_and_limitations.md` and `results/25_cv_trend_cost_benefit/` for the detailed uncertainty estimates and benefit–cost interpretation.

## Author contribution

Project work includes experimental design, benchmark implementation, noisy-circuit simulation, statistical evaluation, held-out-profile validation, interpretation of results, and research documentation.

## Reconstructing the raw CSV datasets

GitHub's web/API upload path did not accept the original raw CSVs as one large text file. Each raw dataset is therefore stored as nine ordered parts, each with its own header row.

From the repository root, run:

```bash
python scripts/merge_dataset_parts.py --dataset development
python scripts/merge_dataset_parts.py --dataset heldout
```

This creates:

- `data/development/17_cv_sweep_raw_combined.csv`
- `data/heldout/19_heldout_cv_raw_combined.csv`

The script checks that all part headers match and omits repeated headers when merging. Each reconstructed dataset should contain 43,200 data rows plus one header row.

## Reproducing the analysis

1. Create a Python environment and install the dependencies listed in `requirements.txt`.
2. Reconstruct the development and held-out datasets using the commands above.
3. Open the notebooks in numerical order. Notebook 12 contains the expanded benchmark; notebooks 17–23 contain sweep, validation, robustness, sensitivity, and benefit–cost analyses; Notebook 24 performs final strategy reconciliation; Notebook 25 analyzes CV trends and cost–benefit behavior.
4. Update local input/output paths in notebook cells when running outside the original Windows environment.

The Notebook 24/25 workflows are post-processing analyses and do not rerun the full quantum simulations. The repository preserves supplied notebook outputs and datasets; the full end-to-end simulation pipeline has not been freshly executed as part of this upload.

### Environment and version notes

The final post-processing notebooks record Python 3.11.0, pandas 2.3.3, and NumPy 1.26.4. The exact Qiskit and Qiskit Aer versions used in the original simulation run were not captured in the final environment manifest, so they are intentionally not pinned to guessed versions. Before attempting a fresh end-to-end reproduction, install a mutually compatible Qiskit/Qiskit Aer pair, verify the run in a clean environment, and record the versions (for example, with `python -m pip show qiskit qiskit-aer`) before updating the dependency pins.


## Key metric definitions

- `success_probability`: fraction of simulated measurement shots in the ideal output support; this is not state fidelity.
- `extra_cx`: transpiled CX count minus logical CX count; it is not a direct SWAP count.
- `total_2q_exposure`: sum of modeled physical CX error rates across compiled CX operations; it is an additive proxy, not an exact circuit failure probability.

## Limitations

- Noise profiles are synthetic; no physical processor or public calibration snapshot was evaluated.
- The model omits T1/T2 relaxation, coherent errors, crosstalk, and temporal calibration drift.
- Five predefined candidate mappings are evaluated per decision; this is not exhaustive mapping search.
- Results are conditional on the tested workloads, topologies, candidate sets, and transpiler configuration.
- Held-out data use independently generated profiles from the same general synthetic model family; this is not external-device validation.
- CV subgroup intervals are pointwise/descriptive and are not multiplicity-adjusted.

## Publication status

No publication or peer-review status is claimed. Please cite a manuscript only once a final citation is available.
