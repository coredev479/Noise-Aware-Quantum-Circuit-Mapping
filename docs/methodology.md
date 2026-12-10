# Methodology

## Objective

The project is a controlled empirical comparison of four mapping-selection rules over a predefined candidate set. It does not introduce a new compiler, router, or mapping algorithm.

## Workloads and hardware graphs

The final study evaluates 12 workloads across four 8-qubit physical coupling graphs: line, ring, 2-by-4 grid, and star. Workload families include GHZ chain/star, Bell pairs, Bernstein–Vazirani, Deutsch–Jozsa balanced, and CNOT ring variants at the supported logical sizes. Candidate mappings are explicitly defined; five candidates are evaluated in each decision group.

## Noise model

The simulator model applies:

- Per-qubit one-qubit depolarizing errors to H and X gates.
- Edge-specific two-qubit depolarizing errors to CX gates.
- Symmetric readout bit-flip errors.

The target mean two-qubit edge error is configured while the coefficient of variation is swept over 0.0, 0.1, ..., 0.8. This varies dispersion while retaining the intended mean scale. The model is synthetic and omits relaxation, coherent error, crosstalk, and temporal calibration effects.

## Compilation and execution settings

The documented final setup uses basis gates H/X/CX, `optimization_level=0`, `routing_method="basic"`, and `seed_transpiler=12345`. Candidate circuit executions use 10,000 shots. The analysis is performed with Python 3.11.0, pandas 2.3.3, and NumPy 1.26.4 in the recorded final notebook manifests. Qiskit and Qiskit Aer package versions should be pinned after checking the original execution environment; they are intentionally not guessed in this repository's requirements file.

## Outcome and exposure definitions

- `success_probability`: fraction of simulated measurement shots belonging to the ideal output set.
- `extra_cx`: transpiled CX count minus the original logical CX count; it should not be interpreted as a direct SWAP count.
- `mean_2q_error`: mean modeled physical error rate across encountered CX operations.
- `total_2q_exposure`: sum of modeled physical CX error rates over the compiled CX operations. This is a cumulative-exposure proxy, not an exact circuit-level failure probability.

## Selection strategies

The decision key is `(circuit, topology, cv_target, hardware_id)`. Each decision has five candidate rows. Tie-breaking is deterministic:

1. Routing lexicographic: `(extra_cx, mapping_uid)`.
2. Mean error only: `(mean_2q_error, mapping_uid)`.
3. Minimum CX then mean error: `(extra_cx, mean_2q_error, mapping_uid)`.
4. Exposure-aware: `(total_2q_exposure, mapping_uid)`.

The outcome `success_probability` is never used to select a mapping. An oracle/retrospective best-outcome rule in earlier exploratory analyses is not treated as a deployable strategy.

## Statistical comparison

The final analysis recomputes selection from raw candidate rows and forms paired, decision-level differences. The recorded cluster bootstrap uses 10,000 replicates and resamples `(topology, hardware_id)` profile clusters, retaining all observations associated with each sampled cluster. The development/held-out seed audit in Notebook 24 reports 20 distinct development seed values and 80 held-out seed values with zero overlap, where the datasets expose the `hardware_seed` field.

CV subgroup intervals and trend analyses are descriptive/pointwise; they are not multiplicity-adjusted. The held-out set consists of new synthetic profiles under the same simulation framework, not a different physical device or independent noise family.
