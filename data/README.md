# Data inventory

The datasets are synthetic simulator outputs, not measurements from physical quantum hardware.

## Raw candidate datasets

- `development/parts/part_001.csv` through `part_009.csv`: the 43,200-row development CV-sweep candidate dataset, stored in nine ordered parts.
- `heldout/parts/part_001.csv` through `part_009.csv`: the 43,200-row held-out CV-sweep candidate dataset, stored in nine ordered parts.

Every part contains the same header row. Use `scripts/merge_dataset_parts.py` to reconstruct the original single-file CSVs. Do not concatenate the part files naively because this would duplicate the header row between parts.

## Other CSV files

- `exploratory/`: descriptive mapping and early-stage summary outputs. These are useful for project history but are not the source of the final canonical overall results.
- `metadata/`: candidate mapping documentation.
- `development/summaries/` and `heldout/summaries/`: CV-sweep strategy summaries and paired/subgroup contrasts.
- `robustness/`: topology/workload robustness and cost/agreement summaries.
- `audits/`: candidate tie audit and selected-mapping agreement results.
- `sensitivity/`: routing tie-break sensitivity tables.
- `final_bootstrap/development/` and `final_bootstrap/heldout/`: final cluster-bootstrap tables by overall, topology, and CV group.

The final four-strategy reconciliation in Notebook 24 supersedes early exploratory overall summaries where definitions differ. In particular, `mean_2q_error_only` and `min_cx_mean_error` are separate baselines.
