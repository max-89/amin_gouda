# Raw-milk cheese authentication from shotgun metagenomes

Analysis code and results for a cross-laboratory benchmark of raw-milk vs pasteurized-milk cheese prediction from public shotgun metagenomes (curatedFoodMetagenomicData, cFMD v1.3.2), compared with a model built only on declared cheese-making metadata, with Mondrian conformal abstention.

Manuscript in preparation for the *International Journal of Food Microbiology*.

## Contents

| Path | What it is |
|---|---|
| `scripts/run_phase1_v3.py` | Cohort curation (790 → 738 strict samples), confound models, CLR / presence–absence / tree models, fusion models, six-test Holm family, random-effects meta-analysis, 200 product-cluster permutations, Mondrian conformal prediction, optional-heat-treatment PDO probe, guilds, SHAP, co-occurrence tests |
| `scripts/run_phase2_v3.py` | Dairy-only pretraining pool (1,523 profiles), Set Transformer (scratch / standard / group-robust training), superiority-rule comparisons, study-identity probe |
| `scripts/generate_paper_figures_v3.py` | Figures F1–F5 and tables T1–T4 from `results_v3/` |
| `results_v3/` | All result files: summaries, paired deltas, permutation nulls, conformal tables, PDO probe, guild/SHAP/co-occurrence tables, out-of-fold predictions (`oof/`), the 20-study label audit (`study_label_audit_20studies.csv`), run log and the trained Set Transformer weights |
| `tables_v3/`, `figures_v3/` | Exported tables and 300-DPI figures |
| `results_v1_kofam/` | KOfam SGB embedding used by Phase 2 (`--v1-results-dir`) |

## Data

The input data are public and are not redistributed here. Download cFMD v1.3.2 from Zenodo (https://doi.org/10.5281/zenodo.20745131) and place `cFMD_v1.3.2.zip`, `cFMD_metadata.tsv` and `cFMD_datasets.tsv` in one folder (e.g. `data/`).

## Run

```
python scripts/run_phase1_v3.py --data-dir data --out-dir results_v3
python scripts/run_phase2_v3.py --data-dir data --out-dir results_v3 --v1-results-dir results_v1_kofam
python scripts/generate_paper_figures_v3.py --results-dir results_v3 --fig-dir figures_v3 --tab-dir tables_v3
```

Phase 2 uses a GPU if one is available. The scripts' default paths point to the authors' machine; pass the arguments above instead.

## Known data caveat

For two single-class studies the cFMD heat-treatment labels disagree with the source papers (FalardeauJ_2023: the paper reports 12 raw-milk cheeses, cFMD labels all 56 profiles pasteurized; SaakC_2023: the paper reports raw milk for one of three cheeses, cFMD labels all 18 profiles pasteurized). The results in `results_v3/` use the labels as distributed in cFMD v1.3.2.

## License

To be added by the authors.
