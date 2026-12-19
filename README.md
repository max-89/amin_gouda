# Raw-milk cheese authentication from shotgun metagenomes

Analysis code and results for a cross-laboratory benchmark of raw-milk vs pasteurized-milk cheese prediction from public shotgun metagenomes (curatedFoodMetagenomicData, cFMD v1.3.2), compared with a model built only on declared cheese-making metadata, with Mondrian conformal abstention.

Manuscript (paper v8) prepared for the *International Journal of Food Microbiology*.

## Current version: paper v8 (corrected records, provenance-based laboratory groups; N = 896)

`paper_v8/` makes run F of `reruns_v7.3/` the primary analysis: six non-cheese culture mixes excluded, rind and core of seven cheeses keyed together, nine milk-species codes corrected, and laboratory groups defined by data provenance (12 groups; UNINA with MASTER_WP4_TEAGASC_1, and the Teagasc, Parma and Dutton studies merged). All text numbers, Tables 1–3, Figs 1–7, Fig. S1, Supplementary Tables S1–S7 and Data T1–T4 come from `reruns_v7.3/runF`; runs E, G and H give the grouping sensitivities (Supplementary Table S7). Start with `paper_v8/HANDOFF_v8.md`; changes are listed in `paper_v8/CHANGELOG_v7.3_to_v8.md`, and figure commands are in `paper_v8/scripts/README_v8_figures.md`.

## Previous version: paper v7.3 (fact-checked; N = 902)

`paper_v7.3/` applies a full fact-check of v7.2 (every number, claim, citation, figure, table and data file; reports in `factcheck_v7.3/`, change list in `paper_v7.3/CHANGELOG_v7.2_to_v7.3.md`). Its analysis numbers are still the published `results_v5`. `reruns_v7.3/` rebuilds the analysis from the public cFMD v1.3.2 Zenodo archive (reproduction plus alternative laboratory groupings and corrected source data); see `factcheck_v7.3/HANDOFF.md` for the decisions these raise.

## Previous version: paper v7.1 (N = 902)

`paper_v7.1/` is the updated IJFM manuscript (`MANUSCRIPT_IJFM_v7.1.md`, `IJFM_Full_Manuscript_v7.1.pdf`, and rebuilt `IJFM_SUBMISSION_LATEX/`) refining the dairy-microbiology explanations (Core-to-Rind asymmetry, conditional CLR weight reversals on *Brevibacterium aurantiacum* and *Streptococcus raffinosi*, per-SGB guild attributions, and *Lactobacillus delbrueckii* within-cell reversal) and improving readability while keeping all verified `v5` analysis results (`N = 902`, `22` studies, `18` laboratory groups) unchanged. See `paper_v7.1/CHANGELOG_v7_to_v7.1.md` for details.

| Path | What it is |
|---|---|
| `paper_v7.2/` | Current manuscript (`MANUSCRIPT_IJFM_v7.2.md`, `IJFM_Full_Manuscript_v7.2.pdf`, LaTeX package): Figs. 1–5 refit to 190 mm print width, new Figs. 6–7, Results 3.7, Supplementary Fig. S1. Results unchanged; see `paper_v7.2/CHANGELOG_v7.1_to_v7.2.md` |
| `paper_v7.1/` | Updated manuscript (`MANUSCRIPT_IJFM_v7.1.md`), rendered PDF (`IJFM_Full_Manuscript_v7.1.pdf`), Supplementary Material, highlights, changelog, figures F1–F5, tables T1–T4 |
| `paper_v7.1/IJFM_SUBMISSION_LATEX/` | Rebuilt Elsevier `cas-sc` LaTeX source, `references.bib`, figures, Supplementary Material PDF |
| `paper_v7.1/scripts/` | Figure generation, manuscript audit, LaTeX build and check, PDF renderer |
| `scripts/run_phase1_v5.py` | Main v5 analysis: 22-study cohort, recipe-only benchmark, CLR and tree models, learned stacking, six-test Holm family, random-effects meta-analysis, permutation nulls, Mondrian conformal prediction, PDO probe, guilds and SHAP |
| `scripts/run_side_a_v5.py` | Recipe-matched (conditional) permutation null and identical-recipe cell analysis |
| `scripts/build_v5_overrides.py`, `scripts/patch_v4_to_v5.py` | BioSample label audit and the v4 to v5 patch |
| `label_overrides/v5_label_overrides.csv` | Heat-treatment labels corrected by the BioSample audit |
| `scripts/colab_v5/` | Helpers used to run v5 on Google Colab |
| `results_v5/` | v5 result files behind the paper, including out-of-fold predictions (`oof/`) |
| `tables_v5/`, `figures_v5/` | Tables and figures exported from the v5 run |

## Earlier versions

| Path | What it is |
|---|---|
| `paper_v7/` | Initial IJFM submission snapshot (`N = 902`, `22` studies, `18` laboratory groups) |
| `paper_v6/` | Paper v6 (N = 738, 20 studies, 2026-11-28): manuscript, results, figures, tables and scripts |
| `scripts/*_v3.py`, `results_v3/`, `tables_v3/`, `figures_v3/` | v3 analysis (N = 738), including the Phase 2 Set Transformer |
| `results_v1_kofam/` | KOfam SGB embedding used by Phase 2 (`--v1-results-dir`) |

## Data

The input data are public and are not redistributed here. Download cFMD v1.3.2 from Zenodo (https://doi.org/10.5281/zenodo.20745131) and place `cFMD_v1.3.2.zip`, `cFMD_metadata.tsv` and `cFMD_datasets.tsv` in one folder (e.g. `data/`).

## Run (v7 results)

```
python scripts/run_phase1_v5.py --data-dir data --overrides-csv label_overrides/v5_label_overrides.csv --out-dir results_v5
python scripts/run_side_a_v5.py --data-dir data --overrides-csv label_overrides/v5_label_overrides.csv --out-dir results_v5
python paper_v7.3/scripts/generate_paper_figures_v7.py --results-dir results_v5 --fig-dir paper_v7.3/figures --tab-dir paper_v7.3/tables
```

The scripts' default paths point to the authors' machines; pass the arguments above instead. The v3 commands are in the history of this file.

The Zenodo file `SegataLab/cFMD-v1.3.2.zip` can be used directly as `data/cFMD_v1.3.2.zip`; extract `cFMD_metadata.tsv` and `cFMD_datasets.tsv` from its top folder into `data/`. Rerunning the commands above this way reproduces the cohort of `results_v5` exactly, and five of its six confirmatory contrasts exactly; the LGO stacking contrast differs slightly (Δ +0.0825 vs +0.0832; Holm p 0.134 vs 0.127; details in `reruns_v7.3/README.md`). The original figure scripts for F6, F7 and FS1 are not in the repository; v8 versions are in `paper_v8/scripts/`.

## Label audit

cFMD v1.3.2 heat-treatment labels were checked against NCBI BioSample records and the source papers. The audit relabeled records in FalardeauJ_2023 and SaakC_2023 and recovered two mixed-milk studies. The corrected labels are in `label_overrides/v5_label_overrides.csv` and are used for all v5 results and paper v7. `results_v3/` and `paper_v6/` use the labels as distributed in cFMD v1.3.2.

## License

To be added by the authors.
