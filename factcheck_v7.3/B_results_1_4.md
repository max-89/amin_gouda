# Fact-check B: Results 3.1–3.4 (manuscript_ijfm_cas_sc.tex lines 187–262)

Ground truth used: `results_v5/phase1_v3_summary.csv`, `phase1_v3_deltas.csv`, `phase1_v3_results.json` (stack weights, RE meta-analysis, permutation_summary), `side_a_v5_summary.json`, `a_cells_pair_counts_v5.csv`, `run_v5*.log`, `paper_v7.2/tables/T1_strict_22study_cohort.csv`, Supplementary S3/S5, and `scripts/run_phase1_v5.py` (`stratified_within_study_auroc`, LGO/LOSO/Tier3 code). Independent recomputation from `results_v5/oof/*.csv` (sklearn `roc_auc_score`, pair-weighted within-study as in the code) for: LGO full-precision AUROCs, complete-metadata LGO without FalardeauJ_2023, per-study Tier1B recipe baselines and Δ without the three no-starter studies, technology/core-rind pair counts, product-unit averaging (unit = study × prod_key × label), and raw-milk fractions by starter × technology.

Summary: 139 claims checked. **MISMATCH 1**, **OVERCLAIM 2** (both minor), **UNVERIFIABLE 1**, the rest VERIFIED. No p-value was attributed to the wrong model or contrast. Every Holm value matches `p_holm_primary`. The same numbers stated elsewhere in the tex (Abstract l.47, l.140, l.333–362) agree once rounded.

## MISMATCH / OVERCLAIM (action items)

| line | claim snippet | source | verdict | correct value + exact suggested replacement |
|---|---|---|---|---|
| 191 | "and 1.2\% raw when technology was unreported" | OOF LGO crosstab: Selected × technology `__MISSING__` = 1/80 raw = 0.0125 | MISMATCH (rounding) | 1/80 = 1.25 %, which rounds half-up to 1.3 % (1.2 only comes from banker's rounding). Replace with "and 1.3\% raw (1 of 80) when technology was unreported". |
| 255 | "Masking the five canonical starter SGBs barely changed LGO discrimination" | summary Tier2B: CLR ws 0.7483→0.7423 (−0.006) but pooled 0.8207→0.7887 (−0.032) | OVERCLAIM (minor) | "Barely" holds for within-study AUROC but not for pooled CLR (−0.032). Suggest: "Masking the five canonical starter SGBs barely changed within-study LGO discrimination". The sentence that follows already reports the pooled drop. |
| 253 | "fixed-hyperparameter tree ensembles performed similarly to nested-tuned CLR logistic regression (0.7483 …)" | summary Tier2B ws: RF 0.7311, HGB 0.7118, XGB 0.7445, LGBM 0.7497 | OVERCLAIM (minor) | The range is 0.7118–0.7497, and HGB sits 0.037 below CLR. No test of equivalence was run. Suggest: "…tree ensembles came within 0.037 of nested-tuned CLR logistic regression (0.7483 …)", or keep "similarly" and add "(range 0.7118–0.7497)". |

## UNVERIFIABLE

| line | claim snippet | source | verdict | note |
|---|---|---|---|---|
| 249 | "uncooked GardonH_2025 … paired cow-milk pasteurized cheeses with raw cheeses that also included goat and ewe milk" | No milk-species column in results_v5 OOF or cell tables | UNVERIFIABLE | The cell itself is confirmed: 1,664 pairs, starter `__MISSING__`, 104 raw / 16 pasteurized samples. The species composition needs a check against the GardonH_2025 cFMD metadata. |

## VERIFIED

### 3.1 Cohort and non-sequencing benchmarks (l.191–193)

| line | claim | source | verdict |
|---|---|---|---|
| 191 | N = 902; 10 mixed n = 640; 12 single-class n = 262 | results.json n_strict, n_mixed_studies; OOF (12 single-class studies, 262 samples) | VERIFIED |
| 191 | Every NWC cheese raw except pasta filata 88.7 % | OOF crosstab NWC: 1.000 for all except Pasta_filata 0.8873 | VERIFIED |
| 191 | Selected 42.0–51.0 % raw in uncooked/semi-cooked/cooked | 0.4202 / 0.5102 / 0.4500 | VERIFIED |
| 191 | Selected pasta filata all raw (n = 22) | 22 samples, raw fraction 1.000 | VERIFIED |
| 191 | Missing starter: uncooked 89.1 %, semi-cooked 84.0 % | 0.8912, 0.8400 | VERIFIED |
| 193 | 5-fold, 10 mixed: CLR 0.789 vs recipe 0.770; protocol 0.359; pooled 0.874 vs 0.863 | Tier1A_All6Mixed: 0.7887 / 0.7699 / 0.3588; 0.8741 / 0.8633 | VERIFIED |
| 193 | LGO: CLR 0.748 vs 0.746; protocol 0.526; pooled 0.821 vs 0.806 | Tier2B: 0.7483 / 0.7458 / 0.5256; 0.8207 / 0.8059 | VERIFIED |
| 193 | Selected non-cooked n = 168, 97 keys | Tier2A_SelectedNonCooked | VERIFIED |
| 193 | recipe 0.569 (5-fold), 0.498 (LGO) | 0.5694, 0.4983 | VERIFIED |
| 193 | CLR 0.854 (5-fold), 0.726 (LGO) | 0.8537, 0.7259 (OOF 0.725906) | VERIFIED |
| 193 | P/A 0.745; equal-weight 0.744 | 0.7450, 0.7437 | VERIFIED |
| 193 | Δ = +0.245, p = 0.0030 (equal-weight vs recipe) | deltas SelectedNonCooked_LeaveLabOut EqualLogit: +0.2454, p 0.0030 | VERIFIED (correct model) |
| 193 | stacking 0.681 | 0.6808 | VERIFIED |
| 193 | Complete metadata n = 445, 199 keys | Tier2A_CompleteMetadata | VERIFIED |
| 193 | CLR 0.843 vs 0.740 (5-fold) | 0.8431 / 0.7396 | VERIFIED |
| 193 | LGO CLR 0.773 vs recipe 0.604 | 0.77321 / 0.60432 | VERIFIED |
| 193 | stacking 0.771, p = 0.0392 | 0.771497; p 0.03920 | VERIFIED |
| 193 | equal-weight 0.775, p = 0.0340 | 0.774923; p 0.0340 | VERIFIED |
| 193 | ex-FalardeauJ: CLR 0.740 vs 0.634, 2,279 pairs, stacking 0.738 | OOF recompute: 0.739798 / 0.633611, 2,279 pairs, 0.737604 | VERIFIED |
| 193 | FalardeauJ recipe AUROC 0.500 by design | OOF per-study recipe 0.5000 (640 pairs) | VERIFIED |
| 193 | Note: "CLR beat recipes" is descriptive | deltas.csv has no CLR-vs-recipe bootstrap; the reported p values are for stacking and equal-weight vs recipe, as the text says | VERIFIED (attribution correct) |

### 3.2 Confirmatory contrasts, stacking, heterogeneity (l.203–225 + Table 2)

| line | claim | source | verdict |
|---|---|---|---|
| 203 | Recipe weights positive in every LGO fold | results.json stack_weights_lgo: 18/18 w_meta > 0 | VERIFIED |
| 203 | 7 mixed labs; 6 in training when one is held out | mixed_labs (7) | VERIFIED |
| 203 | UNINA fold w_meta +0.295, w_CLR +0.203 | 0.29486, 0.20252 | VERIFIED |
| 203 | elsewhere w_meta +0.339 to +1.153 | min FontanaF 0.33859, max GardonH 1.15260 | VERIFIED |
| 203 | LGO stack 0.8290 vs recipe 0.7458, Δ +0.0832 [+0.0068, +0.1551] | deltas row 86 | VERIFIED |
| 203 | p_boot 0.0318, p_holm 0.1272 | 0.031797; 0.127187 | VERIFIED |
| 203 | pooled 0.8764 vs 0.8059, p_boot 0.0002 | deltas row 91 | VERIFIED |
| 203 | equal-weight 0.8246, Δ +0.0788, p 0.0500 | 0.824622; 0.078843; p 0.049975 (B = 2000) | VERIFIED |
| 203 | 22-study LOSO stacking 0.8400, p 0.0166 | Tier2B_LOSO20 (log "LOSO-22", grouped by dataset_name, 22 folds); p 0.0166 | VERIFIED |
| 203 | mixed-only stacking 0.8432, p 0.0040 | deltas row 182 | VERIFIED |
| 203 | one UNINA dataset held out leaves the other four | UNINA lab group = 5 datasets | VERIFIED |
| 203 | 77 optionally thermized excluded; Δ +0.1000, p 0.0184 | thermisation Facoltative = 77 (902 − 825); deltas row 211 | VERIFIED |
| 211 | Only 1 of 6 cleared Holm | p_holm: 0.0012 is the only value < 0.05 | VERIFIED |
| 211 | UNINA→others n = 315, 6 unseen labs | Tier1B: n 315, 6 studies / 6 labs | VERIFIED |
| 211 | 0.6959→0.8556, Δ +0.1597 [+0.0822, +0.2449], p_boot 0.0002, p_holm 0.0012 | deltas row 46 | VERIFIED |
| 211 | GardonH, SantAnnaMF, SaakC lacked starter records | T1: "Not reported" | VERIFIED |
| 211 | their recipe baselines 0.500–0.697 | OOF per-study: SaakC 0.500, SantAnnaMF 0.500, GardonH 0.6972 | VERIFIED |
| 211 | ex-three Δ +0.164 vs +0.160 overall | OOF recompute: 0.8944 − 0.7306 = +0.1637; overall +0.1597 | VERIFIED |
| 211 | reverse n = 325; 0.8409 vs 0.8230, Δ +0.0179, p_holm 1.0000 | deltas row 56 | VERIFIED |
| 211 | within-study 5-fold p_holm ≥ 0.1170 | 0.1170, 0.9191, 1.0000 | VERIFIED |
| 211 | stacking improved GardonH (single-study CV) | 0.6444→0.9041, p 0.0004 (S5) | VERIFIED |
| 211 | underperformed in FalardeauJ (n = 56; CLR 0.4172) | Tier1A FalardeauJ CLR 0.4172; stack 0.2328 vs recipe 0.5, p 0.0346 | VERIFIED |
| 213 | CLR: WolfeBE 0.9375, SantAnnaMF 0.8490, GardonH 0.8114, UNINA 0.7631 (within-study) | Tier2B_LeaveLabOut_Lab_* | VERIFIED |
| 213 | stack vs recipe p 0.0048, 0.0003, 0.0002, 0.8059 (same order) | deltas rows 176, 161, 151, 166 | VERIFIED (correct order). Note: SantAnnaMF p 0.0003 comes from a 3-key lab (B_eff 6,694), which the Table 2 note calls descriptive only. |
| 213 | FalardeauJ 0.6406, WalshAM 0.5775, SaakC 0.5139; p 0.4973, 0.7364, 0.6718 | summary; deltas rows 146, 171, 156 | VERIFIED |
| 213 | k = 7: Q 30.89, τ² 0.0156, I² 80.6 % | RE_LGO_MixedLabs: 30.889, 0.015604, 80.576 | VERIFIED |
| 213 | Δ +0.1238, HKSJ CI [−0.0150, +0.2627], p_HKSJ 0.0719; Wald p 0.0294 | re_est 0.123826; −0.015032 / +0.262684; 0.071861; 0.029396 | VERIFIED |
| 213 | k = 10: Δ +0.1039, I² 79.2 %, CI [−0.0019, +0.2096], p 0.0534; Wald 0.0363 | RE_LGO_6Mixed: 0.103875; 79.18; −0.001886 / +0.209637; 0.053406; 0.036271 | VERIFIED |
| 213 | "not significant" (HKSJ) | p 0.0719 > 0.05 | VERIFIED (wording appropriate) |
| 215 | Uncooked CLR 0.7605, n 277, recipe 0.6322, stack 0.8035 | Tier3_Tech_Uncooked | VERIFIED |
| 215 | GardonH 1,664 of 2,618 pairs | OOF recompute | VERIFIED |
| 215 | Semi-cooked CLR 0.5523, n 78, recipe 0.7256, stack 0.6570 | Tier3_Tech_Semicooked | VERIFIED |
| 215 | UNINA_SM_2025 198 of 277 pairs | OOF recompute | VERIFIED |
| 215 | Cooked n 186, 0 mixed studies, 0.9975 pooled | n_mixed_studies_in_tier 0 (no study holds both classes in this stratum); 0.9975 | VERIFIED |
| 215 | Pasta filata n 96, 0.8697 pooled, 9 pairs in DeFilippisF, CLR 0.0000, stack 0.2222 | summary + OOF recompute | VERIFIED |
| 215 | Core→rind n 218; GardonH 1,358 of 1,574; 0.8520 ws, 0.8351 pooled, stack 0.8780, masked 0.8767 | Tier3_Core_to_Rind + OOF | VERIFIED |
| 215 | Rind→core n 623; 0.6802 ws, 0.5966 pooled, stack 0.7597 | Tier3_Rind_to_Core | VERIFIED |
| T2 | Conf 1 UNINA_SM (99\|78) 0.8954 / 0.9524 / +0.0570 [+0.0066, +0.1277] / 0.0234 / 0.1170 | deltas row 10 | VERIFIED |
| T2 | Conf 2 DeFilippisF (51\|34) 0.9438 / 0.9031 / −0.0407 [−0.1430, +0.0374] / 0.3064 / 0.9191 | row 26 | VERIFIED |
| T2 | Conf 3 WolfeBE (22\|21) 0.8229 / 0.8750 / +0.0521 [−0.1412, +0.2377] / 0.5645 / 1.0000 | row 31 | VERIFIED |
| T2 | Conf 4 LGO (902\|552) | row 86 | VERIFIED |
| T2 | Conf 5 (315\|182) | row 46 | VERIFIED |
| T2 | Conf 6 (325\|163) | row 56 | VERIFIED |
| T2 | Exploratory 10-mixed (640\|345) 0.7699 / 0.8337 / +0.0637 [−0.0442, +0.1582] / 0.1898 | row 41 | VERIFIED |
| T2 | Held-out WolfeBE (22\|21) 0.7292 / 0.9792 / +0.2500 [+0.0588, +0.4939] / 0.0048 | row 176 | VERIFIED |
| T2 | SantAnnaMF (32\|3) 0.5000 / 0.8385 / +0.3385 [+0.2500, +0.4135] / 0.0003 | row 161 | VERIFIED |
| T2 | GardonH (132\|126) 0.6616 / 0.8642 / +0.2026 [+0.1095, +0.3016] / 0.0002 | row 151 | VERIFIED |
| T2 | FalardeauJ (56\|15) 0.5000 / 0.6406 / +0.1406 [−0.3922, +0.5000] / 0.4973 | row 146 | VERIFIED |
| T2 | UNINA (373\|165) 0.8230 / 0.8409 / +0.0179 [−0.0722, +0.1123] / 0.8059 | row 166. Within-study pairs come from the same 325 mixed UNINA samples as Conf 6, so the values are identical. | VERIFIED |
| T2 | SaakC (18\|3) 0.5000 / 0.5139 / +0.0139 [−0.0278, +0.0556] / 0.6718 | row 156 | VERIFIED |
| T2 | WalshAM (55\|14) 0.9320 / 0.8626 / −0.0694 [−0.2976, +0.0769] / 0.7364 | row 171 | VERIFIED |
| T2 note | asterisks = no starter; SantAnnaMF and SaakC also lack curd technology | T1_strict_22study_cohort.csv | VERIFIED. Minor note: WalshAM_2020 also lacks starter for 16 semi-cooked samples (cell `WalshAM×Semicooked×__MISSING__`). It is unasterisked because most of its samples report a starter. |

### 3.3 Permutation nulls (l.247–249)

| line | claim | source | verdict |
|---|---|---|---|
| 247 | 200 permutations, fixed C = 0.05, 18-group LGO | permutation_summary n_perm 200, matched_pipeline | VERIFIED |
| 247 | null 0.5074 ± 0.0469 (pair-weighted); 0.5095 ± 0.0597 (unweighted) | 0.507414 ± 0.046925; 0.509469 ± 0.059725 | VERIFIED |
| 247 | pooled null 0.6818 ± 0.0476; +0.174 higher | 0.681781 ± 0.047573; difference 0.1744 | VERIFIED |
| 247 | 12 single-class studies, 262/902 = 29.0 % | 29.05 % | VERIFIED |
| 247 | observed 0.7366 ws, 0.7322 unweighted, 0.8259 pooled; p 0.0050 | *_matched_fixedC keys; p = 1/201 = 0.004975 | VERIFIED |
| 247 | nested-tuned 0.7483, 0.7570, 0.8207 | *_obs tuned keys | VERIFIED |
| 247 | stacking 0.8074 (null 0.5074 ± 0.0486), 0.8624 pooled (null 0.6651 ± 0.0776), p 0.0050 | Combined_* matched keys | VERIFIED |
| 247 | recipe 0.7566 vs 0.5041 ± 0.0506, p 0.0050 | Gauge_Metadata matched keys | VERIFIED |
| 249 | 1,000 conditional permutations; null 0.5922 ± 0.0374; +0.085 | side_a cond_perm within_study; 0.5922 − 0.5074 = 0.0848 | VERIFIED |
| 249 | 0.7366 cleared by +0.144; p 0.0010; 0/1,000 | k_ge 0, p 0.000999 | VERIFIED |
| 249 | pooled 0.8259 vs 0.7146 ± 0.0345, p 0.0010 | cond_perm pooled | VERIFIED |
| 249 | 14 cells, 2,901 pairs, 216 units [149 raw, 67 past] | a_cells_pair_counts: sums 2,901; 149; 67 | VERIFIED |
| 249 | 0.7163 vs 0.4997 ± 0.0626, p 0.0020, 1/1,000 | within_cell_all | VERIFIED |
| 249 | largest cell GardonH uncooked 1,664 pairs, no starter | cells csv | VERIFIED (species: see UNVERIFIABLE) |
| 249 | 8 complete cells, 929 pairs; FalardeauJ 640, UNINA_SM 241 | cells csv (136 + 105 = 241) | VERIFIED |
| 249 | 0.6233 vs 0.4972 ± 0.1118, p 0.1419 | within_cell_complete: 0.62325, 0.49724 ± 0.11183, p 0.14186 | VERIFIED |

### 3.4 Model-family parity and sensitivity (l.253–255)

| line | claim | source | verdict |
|---|---|---|---|
| 253 | CLR 0.7483 / 0.8207; P/A 0.7379 / 0.8094 | Tier2B | VERIFIED |
| 253 | RF 0.7311 (0.8147), HGB 0.7118 (0.8130), XGB 0.7445 (0.8288), LGBM 0.7497 (0.8164) | Tier2B | VERIFIED |
| 253 | LGBM 0.0014 above CLR | 0.749743 − 0.748348 = 0.001395 | VERIFIED |
| 253 | equal-weight 0.8246, stacking 0.8290, mixed-only stacking 0.8343 | Tier2B | VERIFIED |
| 253 | concat 0.7757, Δ +0.0299 vs recipe, p 0.590 | deltas row 90: +0.0299, p 0.5897 | VERIFIED |
| 255 | masked CLR 0.7483→0.7423; pooled 0.8207→0.7887 | Ctrl_StarterMasked_CLR | VERIFIED |
| 255 | masked P/A 0.7379→0.7619; pooled 0.8094→0.8153 | Ctrl_StarterMasked_PA | VERIFIED |
| 255 | study centering pooled 0.4920, within 0.6346 | Sens_Bio_CLR_TestCentered | VERIFIED |
| 255 | product-unit averaging CLR 0.753 vs 0.748; stacking 0.826 vs 0.829 | OOF recompute (unit = study × prod_key × label, 554 units): 0.7533; 0.8263 | VERIFIED |
| figs | F1/F2/F3 captions (k = 7 / 10, HKSJ, six Holm tests, four combiners, asterisks) | generate_paper_figures_v7.py / rebuild_f1_f5_190mm.py use RE_LGO_MixedLabs + RE_LGO_6Mixed HKSJ, and EQ / Concat / Stack / MixedStack | VERIFIED (script level; panels were not inspected visually) |

### Cross-paper consistency (same numbers elsewhere in the tex)
Abstract l.47 (0.748, 0.737, 0.592, 0.716 p 0.002, 0.623 p 0.142, pooled null 0.682, 0.773 vs 0.604, 0.829 vs 0.746 Holm 0.127, 0.856 vs 0.696 Holm 0.001, 0.514–0.641, I² 80.6 %, HKSJ p 0.072), l.140 (UNINA 48.0 % of 6,811 pairs = 3,271/6,811), l.333 (0.6233, p 0.1419), l.337 (Holm p 0.127), l.339 (CLR 0.763–0.938; 0.514–0.641), l.343 (0.8520, 0.8767, 0.6802), l.354 (UNINA 48.0 %, GardonH 27.3 % = 1,856/6,811; CLR 0.753 vs 0.748), l.362 (Conclusions): all agree with the Results values once rounded. VERIFIED.
