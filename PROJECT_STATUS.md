# Project status and reproducibility notes

- The included notebooks were supplied by the project author. Notebook 24 and Notebook 25 are the latest final reconciliation and CV/cost–benefit analysis artifacts in the uploaded set.
- The final analysis notebooks are post-processing only; they do not rerun quantum simulations.
- The final development and held-out files each contain 43,200 candidate rows and 8,640 decision groups.
- The final seed audit reports 20 unique development seeds, 80 unique held-out seeds, and zero overlap.
- The included source files are the revised benchmark core, 8-qubit topology support, and extended workload suite supplied with the project.
- This packaging step did not execute the full simulation pipeline or rerun the analysis. The output tables are retained notebook outputs.
- The notebooks were developed with local Windows paths. For portability, adjust the path candidate lists near the beginning of the analysis cells to the included `data/development/` and `data/heldout/` locations.
