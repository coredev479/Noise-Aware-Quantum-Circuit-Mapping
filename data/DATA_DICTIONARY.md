# Data dictionary

The two raw CV-sweep candidate datasets share the following columns.

| Column | Meaning |
|---|---|
| `circuit` | Workload/circuit identifier. |
| `topology` | Physical coupling graph (`line_8`, `ring_8`, `grid_2x4`, or `star_8`). |
| `logical_qubits` | Number of logical qubits in the workload. |
| `heterogeneity`, `cv_label` | Human-readable label for the target coefficient-of-variation condition. |
| `cv_target`, `cv_target_exposure` | Target coefficient of variation for the edge-error profile. |
| `hardware_id` | Identifier for a generated hardware profile within an experimental condition. |
| `hardware_seed` | Seed used to generate a synthetic hardware profile. |
| `mapping` | Candidate mapping label. |
| `mapping_uid` | Unique candidate mapping identifier. |
| `mapping_role` | Descriptive role/category for the candidate layout. |
| `physical_qubits` | Physical qubits selected by the mapping. |
| `free_physical_qubit_count` | Number of unused physical qubits. |
| `logical_cx_count` | CX count in the original logical circuit. |
| `cx_count`, `h_count`, `x_count`, `depth` | Compiled circuit gate counts and depth. |
| `extra_cx` | Compiled CX count minus logical CX count; not a direct SWAP count. |
| `success_probability` | Fraction of shots in the ideal output support; not state fidelity. |
| `realized_cv_1q`, `realized_cv_ro`, `realized_cv_2q` | Realized coefficients of variation for 1Q, readout, and 2Q error profiles. |
| `total_1q_exposure`, `total_2q_exposure`, `total_readout_exposure` | Sum of modeled error rates over operations of the corresponding type. |
| `mean_1q_error`, `mean_2q_error`, `mean_readout_error` | Mean modeled error rate over encountered operations of the corresponding type. |
| `one_q_count`, `h_count_exposure`, `x_count_exposure`, `cx_count_exposure`, `measure_count` | Operation counts used in the exposure calculation. |

## Important interpretation notes

- `total_2q_exposure` is an additive sum of modeled physical CX error rates, not an exact circuit failure probability.
- `success_probability` is measured from noisy shot outcomes and the ideal output support, not a state-fidelity estimate.
- Development and held-out candidate rows are paired by decision keys in the analyses. The final notebooks use the decision key `(circuit, topology, cv_target, hardware_id)`.
- The `heterogeneity`/CV values describe the synthetic hardware-error profile. They are not measurements of a real device's calibration drift or error distribution.

Other CSVs are summary, candidate-audit, robustness, sensitivity, or bootstrap tables; their column names are preserved from the uploaded analysis outputs.
