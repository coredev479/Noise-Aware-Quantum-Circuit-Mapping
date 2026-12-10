# Data inventory

- `development/17_cv_sweep_raw_combined.csv`: final development candidate dataset (43,200 rows).
- `heldout/19_heldout_cv_raw_combined.csv`: final held-out candidate dataset (43,200 rows).
- `summaries/`: selected final cluster-bootstrap tables by dataset, CV, and topology.

The raw candidate CSVs are retained so that the final selection and post-processing analyses can be independently recomputed. They are generated simulation data, not measurements from a physical quantum processor. The early `overall_strategy_summary` is clearly labelled exploratory and must not be used instead of Notebook 24/25's final reconciled values.
