# Paper v6: decisions and the evidence behind them (2026-11-28)

| # | Decision | Evidence | Where in the paper |
|---|---|---|---|
| 1 | Final numbers come from `run_phase1_v4.py` (v3 + 3 bug fixes, no new tests) | Colab run `VERDICT PASS units=22/22`; all main tiers identical to v3 (567 of 572 rows; 5 study-centered rows differ by ≤ 0.0017) | all Results |
| 2 | Permutation test: observed AUROC computed with the same fixed-C pipeline as the null | v3 compared a tuned observed value with a fixed-C null (`run_phase1_v3.py:612` vs `:1435`). Matched: within-study 0.7225 vs 0.506, p = 0.005; pooled 0.8294 vs 0.756, p = 0.020 (was 0.075) | Abstract, 2.5, 3.3, 4.1, Fig. 2B |
| 3 | Non-cooked subset = selected starter + {Uncooked, Semicooked}, n = 168 (author's choice) | v3 filter let in 80 unknown-technology rows (79 pasteurized); n = 190 variant also run for comparison | 2.2, 3.1 |
| 4 | Table 6 and Fig. 5 prevalences counted per study × product key × label | v3 mixed labels inside the Asiago and Jasper_Hill_Farm keys; 57 pasteurized values changed, raw values and all odds ratios unchanged | 3.6, Table 6, Fig. 5 |
| 5 | "Pre-specified" replaced by the actual timing | `PAPER_PLOT.md` (2026-11-27 15:40) pre-registers the primary endpoint and the superiority rule; the six-test family was fixed after round 1 | 2.4, 2.5 |
| 6 | FalardeauJ_2023 and SaakC_2023 kept with the cFMD labels; conflict stated | Source papers report raw-milk cheeses; cFMD labels all pasteurized; no label-sensitivity run (author: no new tests) | Table 2 note, Limitation 3 |
| 7 | Study-identity probe claim removed | The probe pools embeddings from 16 fold networks (`run_phase2_v3.py:693-694`) | 3.4, 4.4, 5 |
| 8 | Conformal: "near-nominal within one laboratory group (8 pasteurized calibration products)"; PDO 36/78 raw calls added to the Abstract | Recomputed: 8 products per split; `phase1_facoltative_v3.csv` crosstab | Abstract, 3.5, 4.5 |
| 9 | Learned stacking: LOSO result added (0.8158 vs 0.8135, p = 0.81); "simple cause" softened | Verified recomputation; failure is in the Naples fold | Abstract, 3.2, 4.2 |
| 10 | HKSJ p reported with the HKSJ interval (0.0977; Wald 0.0730 kept) | `phase1_v3_results.json` re_meta_analysis | 3.2 |
| 11 | Two MetaRefSGB database versions stated (Mar22 309, Jan25 329, unlisted 100) | `cFMD_datasets.tsv` | 2.1, Limitation 8 |
| 12 | Vovk book cited as the 2nd edition (2022) | The edition downloaded and checked; both claims found | 1.3, 2.6, 4.5 |
| 13 | Coelho 2022 sentences narrowed to what the full text says | Full-text check | 1.2, 4.3 |

Not done: figure style polish (stopped at the author's request); `[AUTHORS: ...]` placeholders; Supplementary Table S1 label audit; the sciwrite pass on Results/Discussion is running and will replace `MANUSCRIPT_IJFM_v6.md` when it is verified.
