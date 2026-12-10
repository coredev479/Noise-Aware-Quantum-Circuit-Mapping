# Project status and reproducibility notes

- Original benchmark source files are preserved in `src/`.
- Experimental notebooks supplied for this repository are notebooks 12–15 and 17–25. Notebook 16 was not included in the uploaded source materials.
- The final development and held-out CV-sweep datasets each contain 43,200 candidate rows and 8,640 decision groups. Each is stored in nine ordered CSV parts with repeated headers; use `scripts/merge_dataset_parts.py` to reconstruct the original CSV.
- Notebook 24 is the final strategy reconciliation; Notebook 25 contains CV trend and cost–benefit analysis.
- The reported seed audit found no overlap between the included development and held-out seed inventories (20 development seeds, 80 held-out seeds).
- The analysis notebooks retain saved outputs. The full simulation/analysis pipeline was not freshly executed as part of GitHub packaging.
- The notebooks include local Windows path assumptions. Adjust input/output path candidates for your environment before rerunning them.
- The uploaded source code is the project author's original supplied code; the Python source and notebooks should be reviewed in a fresh environment before claiming full end-to-end reproducibility.
