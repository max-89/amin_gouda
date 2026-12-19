# Paper v8 figures

All v8 figures come from run F (`reruns_v7.3/runF`, corrected records + provenance-based laboratory groups).

```bash
# 1. One results folder per run: phase1_* outputs, side-A outputs and oof/ in the same folder
RES=out/resF          # = out/runF/* + out/runF_sideA/* (a_*_v5.csv, side_a_v5_summary.json)
# 2. Cohort dump used by Figs 6, 7 (meta + abundance matrix), with the run's settings
LAB_MAP=C EXCLUDE_SAMPLES=reruns_v7.3/inputs/exclude_samples.csv CFMD_DATA_DIR=data COHORT_DIR=cohort \
  python3 -I paper_v8/scripts/dump_cohort.py F reruns_v7.3/inputs/overrides_corrected.csv
# 3. Figures
RES_DIR=$RES FIG_DIR=paper_v8/figures python3 paper_v8/scripts/rebuild_f1_f5_190mm.py        # Figs 1-5
RES_DIR=$RES FIG_DIR=paper_v8/figures COHORT_TAG=F COHORT_DIR=cohort python3 paper_v8/scripts/make_f6.py   # Fig 6
RES_DIR=$RES FIG_DIR=paper_v8/figures COHORT_TAG=F COHORT_DIR=cohort python3 paper_v8/scripts/make_f7.py   # Fig 7
FIG_DIR=paper_v8/figures python3 paper_v8/scripts/make_fs1.py                                 # Fig S1 (text values are typed in)
```

`make_f6.py`, `make_f7.py` and `make_fs1.py` are new in v8: the original scripts for these three figures were not in the repository, so they were rewritten to match the earlier layouts. `make_f7.py` reproduces the published PCA numbers exactly when run on the run-A cohort. Fonts: Arial if installed, otherwise Liberation Sans (metric-compatible).

`v8_build/` holds the one-off helpers that assembled the v8 text from v7.3 (paragraph replacements, Table 1-3 and supplement tables from the run F outputs, tex-to-Markdown conversion). They contain the absolute paths of the build session and are kept for provenance.
