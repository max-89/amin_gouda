# Reruns for the v7.3 fact-check (18–19 Dec 2026)

All runs rebuild the cohort from the public cFMD v1.3.2 Zenodo archive (https://doi.org/10.5281/zenodo.20745131) and use the v5 pipeline. The comparison of every confirmatory statistic is Supplementary Table S7 (`S7_sensitivity.md`/`.csv` here and in the supplement).

| Run | Lab grouping | Data | Purpose |
|---|---|---|---|
| `runA` | Published (18 groups) | As published (N = 902) | Reproduction of `results_v5/` |
| `runB` | B: Teagasc ×5, Parma ×2, Dutton ×2 merged (12 groups) | As published | Sensitivity |
| `runC` | **C: provenance-based** (MASTER_WP4_TEAGASC_1 with UNINA; Teagasc ×4, Parma ×2, Dutton ×2 merged; 12 groups) | As published | Sensitivity (v8 grouping, uncorrected records; the v8 primary is `runF`) |
| `runD` | D: UNINA and all Teagasc as one block (11 groups) | As published | Most conservative sensitivity |
| `runE` | Published (18 groups) | Corrected (N = 896): rind/core keys, 6 culture mixes excluded, 9 milk species, SantAnnaMF W key | Effect of the data corrections |
| `runF` | C (12 groups) | Corrected (N = 896) | **Primary analysis of paper v8** |
| `runG` | D (11 groups) | Corrected (N = 896) | v8 sensitivity: UNINA + Teagasc block |
| `runH` | B (12 groups) | Corrected (N = 896) | v8 sensitivity: MASTER_WP4_TEAGASC_1 with Teagasc |

Each run folder holds the pipeline summary files (`phase1_v3_*.json/csv`, conformal, probe, top SGBs, guilds, permutation null) and `side_a/` (recipe-matched permutation null, 1,000 permutations). Logs have library warnings stripped. Out-of-fold predictions are in the handoff zip, not in the repo.

## Environment

Python 3.13.18; scikit-learn 1.10.0, XGBoost 3.4.1, LightGBM 4.7.0, SHAP 0.54.1, NumPy 2.5.3, pandas 3.0.5, SciPy 1.18.1, joblib 1.6.0; `OMP_NUM_THREADS=2 LOKY_MAX_CPU_COUNT=2 PYTHONHASHSEED=0`. The published v5 numbers came from a Google Colab run (Python 3.13, library versions not recorded). With these versions, run A matches them exactly except for nested-C CLR (LGO 0.751 vs 0.748: tied inner-CV choices of C resolve differently), LGO learned stacking built on it (0.828 vs 0.829), and random forest / gradient boosting.

## Commands

```bash
# data/: the Zenodo file SegataLab/cFMD-v1.3.2.zip saved as data/cFMD_v1.3.2.zip, plus
#        cFMD_metadata.tsv and cFMD_datasets.tsv extracted from its top folder
S=reruns_v7.3/scripts          # run_phase1_v5.py here = published code + opt-in hooks (identical with no env vars)
OV=label_overrides/v5_label_overrides.csv
export OMP_NUM_THREADS=2 LOKY_MAX_CPU_COUNT=2 PYTHONHASHSEED=0

# A (reproduction), B/C/D (lab groupings: LAB_MAP=B|C|D)
LAB_MAP=C python $S/run_phase1_v5.py --data-dir data --overrides-csv $OV --out-dir out/runC --n-perm 200 --n-boot 10000
LAB_MAP=C python $S/run_side_a_v5.py --data-dir data --overrides-csv $OV --out-dir out/runC/side_a --n-perm 1000

# E/F (corrected data): corrected overrides + exclusion list
export EXCLUDE_SAMPLES=reruns_v7.3/inputs/exclude_samples.csv
LAB_MAP=C python $S/run_phase1_v5.py --data-dir data --overrides-csv reruns_v7.3/inputs/overrides_corrected.csv --out-dir out/runF --n-perm 200 --n-boot 10000
LAB_MAP=C python $S/run_side_a_v5.py --data-dir data --overrides-csv reruns_v7.3/inputs/overrides_corrected.csv --out-dir out/runF/side_a --n-perm 1000
# G and H (v8 sensitivities): same as E/F with LAB_MAP=D (G) or LAB_MAP=B (H)
```

`run_side_a_v5.py` imports the `run_phase1_v5.py` that sits next to it, so the hooks apply to both scripts. `compare_runs.py` and `make_s7.py` build the v7.3 comparison tables; `make_s7_v8.py` builds Supplementary Table S7 of paper v8 (`S7_v8.md`/`.csv`). Edit the path constants at the top of each.

## Corrected inputs

- `inputs/overrides_corrected.csv`: the published 238 override rows, with SRR30729963 moved to cheese W (SRA library WCS2), plus 22 relabel rows: rind/core of one cheese under one key (UNINA_SM_2025 pecorino wheels C and D; WalshAM_2020 CS_32/41/47 pairs and CS_42 with CS_R42 "Mild"; LeechJ_2020 FS00a/b) and milk species fixed from the product names (FFOOD_248/281 Water_buffalo; FFOOD_321/323/328/407 Sheep; probe FFOOD_224 Water_buffalo and FFOOD_226 Sheep; WolfeBE 894_Twig_Tomme Goat). Every relabel row copies all other fields from the source, so only the named field changes.
- `inputs/exclude_samples.csv`: BertuzziAS_2018 ERS2032125–ERS2032130, commercial smear-culture mixes (ENA titles D1–D3, S1–S3), excluded by the same rule as PfeferT.
