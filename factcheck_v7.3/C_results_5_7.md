# Fact-check C: Results 3.5–3.7 (manuscript_ijfm_cas_sc.tex lines 263–326)

Scope: §3.5 conformal abstention and PDO calls (l.263–269), Fig. 4 caption (l.274), Table 3 (l.277–297), §3.6 guilds and biomarkers (l.299–303), Fig. 5 and Fig. 6 captions (l.308, l.314), §3.7 PCA (l.317–319) and Fig. 7 caption (l.324). The manuscript was not edited.

Ground truth used:
- `results_v5/phase1_conformal_v3.csv`, which is identical to `paper_v7.2/tables/T3_*.csv` apart from float noise.
- `phase1_facoltative_v3.csv`, `phase1_guild_summary_v3.csv`, `phase1_top_sgbs_v3.csv`, `a_taxa_within_cell_v5.csv`, `a_cells_pair_counts_v5.csv`, `side_a_v5_summary.json`, `phase1_v3_results.json` and `run_v5*.log`.
- Code: `scripts/run_phase1_v5.py` (`mondrian_conformal_exact`, `stratified_product_split`, `run_fixed_model_conformal_suite`, `assign_dairy_guild`, `KIT_CONTAMINANT_GENERA`, `compute_biomarkers_guilds_and_cooccurrence`), `scripts/run_side_a_v5.py` (product-pair weighting) and `paper_v7.2/scripts/rebuild_p1_p2_p4_p5_190mm.py` (Fig. 7 PCA).
- Rendered figures F4–F7 (PNG) and the Supplementary S3C, S4 and S6 tables.
- Literature: Salter et al. 2014, Table 1 (PMC4228153); Quigley et al. 2016 (*mSystems* 1:e00023-16); LPSN entry for *Streptococcus raffinosi*.

Independent recomputation:
- **Within-UNINA conformal split.** I re-ran `stratified_product_split` on `oof_Tier2B_LGO.csv` with seeds 42–46 and 142–146, and it reproduced the CSV means exactly (cal 72.2/10.2; test 89.0). The per-seed pasteurized calibration counts were 9, 10, 15, 8 and 9 samples, always from 8 products. *q₀* = ∞ when ⌈(n₀+1)(1−α)⌉ > n₀.
- **PDO decisions.** Crosstab of `phase1_facoltative_v3.csv`.
- **Guild totals and ranks.** Re-aggregated from `phase1_top_sgbs_v3.csv`.
- **Matched-cell pairs.** Product pairs = Σ n_raw_prod × n_past_prod.
- **Pooled detections.** Thermus detection counts = pooled prevalence × 656 raw or 246 pasteurized samples.

**Summary: 112 claims checked. MISMATCH 1 (a two-part citation and method-description issue that recurs at l.185 and l.308), OVERCLAIM 0, UNVERIFIABLE 3 (minor), the rest VERIFIED.** Every number in §3.5–3.7, Table 3, and the Fig. 4–7 captions matches ground truth after rounding. The same numbers stated elsewhere in the tex (l.47, 81, 96, 140, 181, 185, 211, 249, 333, 345, 349, 362) agree. *Thermus thermophilus* is genuinely *Thermus* in the data: SGB17566, `p__Deinococcota|f__Thermaceae|g__Thermus`, rank 12. It is distinct from *Streptococcus thermophilus* (SGB8002, `g__Streptococcus`, Starters guild, masked starter, rank 61). No *Thermus*/*Streptococcus* mix-up exists anywhere in l.263–326.

## MISMATCH / OVERCLAIM (action items)

| line | claim snippet | source | verdict | correct value + exact suggested replacement |
|---|---|---|---|---|
| 308 (Fig. 5 caption); same claim at 185 (Methods) | "kit-risk = SGBs flagged as possible reagent contaminants by genus match to \citet{Salter2014}, excluding \textit{Thermus}"; l.185: "flagged against \citet{Salter2014}, excluding genus \textit{Thermus} because …" | Salter 2014 Table 1 (PMC4228153): the Deinococcus-Thermus row lists only *Deinococcus*, and *Thermus* is not a listed genus. Code `KIT_CONTAMINANT_GENERA` holds 11 genera: *Cutibacterium, Bradyrhizobium, Sphingomonas, Ralstonia, Methylobacterium, Burkholderia, Acinetobacter, Stenotrophomonas, Novosphingobium, Comamonas, Brevundimonas*. Salter-listed genera that the code does not flag: *Pseudomonas, Psychrobacter, Corynebacterium, Brevibacterium, Brochothrix, Streptococcus*. | MISMATCH (citation / method description) | (1) "Excluding *Thermus*" implies Salter lists *Thermus*, and it does not. A reviewer checking Table 1 will catch this. (2) The flag uses an 11-genus subset, not a full genus match. The counts (12 in Other, 11 in Psychrotrophs, 0 elsewhere) are correct for that subset. **Fig. 5 caption replacement:** "kit-risk = SGBs in 11 common non-dairy reagent-contaminant genera listed by \citet{Salter2014} (Methods); shown where non-zero." **l.185 replacement:** "Possible reagent contaminants were flagged when the SGB belonged to one of 11 non-dairy reagent-contaminant genera listed by \citet{Salter2014} (\textit{Acinetobacter}, \textit{Bradyrhizobium}, \textit{Brevundimonas}, \textit{Burkholderia}, \textit{Comamonas}, \textit{Cutibacterium}, \textit{Methylobacterium}, \textit{Novosphingobium}, \textit{Ralstonia}, \textit{Sphingomonas}, \textit{Stenotrophomonas}); dairy-typical genera on that list (e.g., \textit{Pseudomonas}, \textit{Corynebacterium}, \textit{Brevibacterium}) were not flagged." If you want to keep the *Thermus* rationale, append: "\textit{Thermus}, a thermophile that causes pink discoloration in cheese \citep{Quigley2016}, was likewise treated as a genuine dairy taxon." |

## UNVERIFIABLE (minor)

| line | claim snippet | source | verdict | note / suggested replacement |
|---|---|---|---|---|
| 303 | "the pasteurized pink-defect cohort \citep{Quigley2016} contributed 10 of the 48" | Data: QuigleyL_2016 = 10 samples, all pasteurized, *Thermus* prevalence 1.0, so the count of 10 is VERIFIED. Quigley 2016 sequenced defective **and** control cheeses. | UNVERIFIABLE (descriptor) | The metadata do not say whether all 10 profiles are defective cheeses. Safer wording: "the pasteurized cheeses of the pink-discoloration study \citep{Quigley2016} contributed 10 of the 48". |
| 269 / 274 | 19 DecadtH_2024 "Noord_Hollandse_Gouda" counted among "optional-heat-treatment PDO cheeses" | `phase1_facoltative_v3.csv`: commercial_name Noord_Hollandse_Gouda, milk_processing = Pasteurized, so the "labeled pasteurized in cFMD" part is VERIFIED. | UNVERIFIABLE | I could not confirm from public sources whether the Noord-Hollandse Gouda PDO specification permits raw milk, which is what qualifies it as "optional". Check the RVO product dossier (BOB Noord-Hollandse Gouda). If pasteurization is mandatory, describe these 19 as "PDO Gouda" rather than "optional-heat-treatment". |
| 319 | "Milk treatment explained 3.1\% and 4.2\% … at most 18.7\% … (the third) … richness 39.2\% and 35.4\%" | The abundance matrix is not in the repo (script reads `H:\Amin_gouda\…`), so I could not recompute. F7 panel D prints these as integers 3, 4, 19, 39 and 35. | VERIFIED to the integer; decimals UNVERIFIABLE | They agree with the figure after rounding. The figure text boxes print the exact values 54.4 %, 11.9 %, 0.6/1.0/5.3 % and Lab R² 0.0 % after centering, and those match the text. |

Side note (no manuscript change needed): `side_a_v5_summary.json` field `table4_dir_agree_v4 = 10` uses the stale v4 6-study directions, in which *L. delbrueckii* was −1. Recomputed against the current 10-study mean differences (`mixed_6study_prod_prev_diff`), 9 of 12 match: *L. delbrueckii* reverses, and *T. thermophilus* (0) and *S. raffinosi* (0) do not keep their direction. The manuscript's "9 of 12" is correct.

## VERIFIED

### 3.5 Conformal abstention (l.265–269)

| line | claim | source | verdict |
|---|---|---|---|
| 265 | 36 conformal configurations, CLR + learned stacking, α ∈ {0.05, 0.10} | 9 splits × 2 models × 2 α = 36 rows; log "conformal rows=36" | VERIFIED |
| 265 | none abstained trivially above 95 % | `is_trivial_abstain` all False; max abstain 0.8674 | VERIFIED |
| 265 | maximum no-call 86.7 % inside UNINA at α = 0.05 | CLR InUNINA α=.05 abstain 0.86742 | VERIFIED |
| 265 | 8 pasteurized calibration products per split, mean 10.2 samples | Reproduced split: 8 products in all 5 seeds; samples 9/10/15/8/9 → 10.2; CSV n_cal_past 10.2 | VERIFIED |
| 265 | *q₀* infinite in 1 of 5 splits at α = 0.10 for both models (8 calibration samples) | Seed 45: n₀ = 8 → ⌈9 × 0.9⌉ = 9 > 8 → ∞; the other seeds have n₀ ≥ 9 and are finite; same calibration set for both models | VERIFIED |
| 265 | infinite in all 5 splits at α = 0.05 | n₀ ≤ 15 < 19 needed | VERIFIED |
| 265 | stacking 0.923 coverage, 26.0 % abstention, 85.1 % single-label accuracy | 0.92315 / 0.25969 / 0.85057 | VERIFIED |
| 265 | CLR 0.879, 45.8 %, 71.5 % | 0.87903 / 0.45849 / 0.71530 | VERIFIED |
| 267 | UNINA → other mixed labs n = 315, 6 unseen labs, 197 raw | n_test 315, n_test_raw 197; mixed labs = 7 incl. UNINA | VERIFIED |
| 267 | raw coverage 0.594 CLR, 0.753 stacking | 0.59391 / 0.75330 | VERIFIED |
| 267 | others → UNINA n = 325; past. coverage 0.550 CLR, 0.771 stacking | 325; 0.5500 / 0.77143 | VERIFIED |
| 267 | cooked curd CLR 0.981 | 0.98065 | VERIFIED |
| 267 | uncooked 0.682; 4.1 % empty under stacking | 0.68231; stack empty 0.04116 | VERIFIED |
| 267 | semi-cooked 0.759; 0.636 pasteurized | 0.75897; 0.63571 | VERIFIED |
| 267 | pasta filata: 2 past. test products, 9 samples; past. cov 0.489 CLR, 0.000 stacking | n_test_past_prods 2, n_test_past 9; 0.48889 / 0.0 | VERIFIED |
| 267 | stacking technology rows in Supplementary Table T3 | T3 CSV contains all Combined_Stack TechShift rows | VERIFIED |
| 269 | 200 optional PDO; α = 0.10 | facoltative CSV 200 rows; code uses 0.90 quantile | VERIFIED |
| 269 | CLR abstained on 18 of 19 (94.7 %) DecadtH_2024, labeled pasteurized; 1 past., 0 raw | Unseen_Study_PDO: ABSTAIN 18, CERTIFY_PAST 1, CERTIFY_RAW 0 | VERIFIED |
| 269 | 181 PDO profiles from training-cohort labs, scored leave-lab-out | LeaveLabOut_PDO 181; labs UNINA, WalshAM_2020, WolfeBE_2014, YangC_2021, YasirM_2023, all in the 18 strict lab groups | VERIFIED |
| 269 | 86 of 103 (83.5 %) raw-declared → raw call; 16 no call (15.5 %); 1 past. | 86/16/1 of 103 | VERIFIED |
| 269 | 78 past.-declared; 34 (43.6 %) raw calls, 33 from UNINA; 31 abstained (39.7 %); 13 (16.7 %) past. | 34/31/13 of 78; UNINA raw calls 33 (WalshAM 1) | VERIFIED |
| 47, 349, 362 | "34 of 78", "34 raw-milk calls (43.6 %; 33 from UNINA)", "43.6 %" | same | VERIFIED |
| 96 | 103 raw- and 97 pasteurized-declared PDO | 103 raw; 78 + 19 = 97 pasteurized | VERIFIED |

### Fig. 4 caption (l.274)

| line | claim | source | verdict |
|---|---|---|---|
| 274 | (A) CLR coverage of Table 3 splits vs 90 % target | F4A bars match the Table 3 CLR values | VERIFIED |
| 274 | (B) no-call vs single-label accuracy for every split and model | F4B: 9 CLR + 9 stacking points match the CSV (e.g., Within UNINA CLR 45.8/71.5; UNINA→others all stack 42.8/79.2) | VERIFIED |
| 274 | "UNINA→others all" point uses all 529 non-UNINA targets (S6) | n_test 529 | VERIFIED |
| 274 | (C) 200 PDO (181 leave-lab-out, 19 unseen DecadtH_2024) | F4C bars 83/16/1, 44/40/17, 95/5 match the counts | VERIFIED |

### Table 3 (l.285–294), every cell

| row | values in tex | CSV (α = 0.10) | verdict |
|---|---|---|---|
| Within UNINA (72.2/10.2; 89) CLR | 0.879, 0.858, 0.976, 1.46, 45.8, 0.0, 71.5 | 0.8790, 0.8577, 0.9765, 1.4585, 0.4585, 0, 0.7153 | VERIFIED |
| Within UNINA stacking | 0.923, 0.916, 0.953, 1.26, 26.0, 0.0, 85.1 | 0.9231, 0.9159, 0.9529, 1.2597, 0.2597, 0, 0.8506 | VERIFIED |
| UNINA→others mixed (116.8/22.4; 315) CLR | 0.745, 0.594, 0.998, 1.44, 43.7, 0.0, 54.9 | 0.7454, 0.5939, 0.9983, 1.4375, 0.4375, 0, 0.5490 | VERIFIED |
| UNINA→others mixed stacking | 0.846, 0.753, 1.000, 1.47, 47.2, 0.0, 72.3 | 0.8457, 0.7533, 1.0, 1.4717, 0.4717, 0, 0.7233 | VERIFIED |
| Others→UNINA mixed (119.4/65.0; 325) CLR | 0.906, 0.980, 0.550, 1.13, 13.2, 0.0, 89.2 | 0.9058, 0.9799, 0.5500, 1.1323, 0.1323, 0, 0.8919 | VERIFIED |
| Others→UNINA mixed stacking | 0.870, 0.890, 0.771, 1.13, 13.0, 0.4, 85.2 | 0.8695, 0.8900, 0.7714, 1.1262, 0.1305, 0.0043, 0.8518 | VERIFIED |
| Uncooked (154.8/49.0; 277) CLR | 0.682, 0.658, 0.736, 1.17, 19.2, 2.2, 62.1 | 0.6823, 0.6583, 0.7365, 1.1697, 0.1921, 0.0224, 0.6214 | VERIFIED |
| Semi-cooked (200.4/63.8; 78) CLR | 0.759, 0.828, 0.636, 1.17, 16.9, 0.0, 71.0 | 0.7590, 0.8280, 0.6357, 1.1692, 0.1692, 0, 0.7101 | VERIFIED |
| Cooked curd (158.8/65.2; 186) CLR | 0.981, 0.983, 0.964, 1.29, 28.8, 0.0, 95.4 | 0.9806, 0.9829, 0.9636, 1.2882, 0.2882, 0, 0.9539 | VERIFIED |
| Pasta filata (177.2/78.4; 96) CLR | 0.946, 0.993, 0.489, 1.14, 14.0, 0.0, 93.7 | 0.9458, 0.9931, 0.4889, 1.1396, 0.1396, 0, 0.9371 | VERIFIED |
| Supp. S6 (UNINA→others all, 529) | CLR 0.781/0.659/0.999/1.46/45.9/0.0/59.3; stack 0.884/0.847/0.952/1.43/42.8/0.0/79.2 | identical after rounding | VERIFIED |

### 3.6 Guilds (l.301)

| line | claim | source | verdict |
|---|---|---|---|
| 301 | 586 SGBs retained at ≥ 5 strict samples | `FoldCLRTransform(min_prev=5)`; top_sgbs 586 rows | VERIFIED |
| 301 | summed mean |SHAP|: ungrouped 7.746, psychrotrophs/Enterobacterales 4.195, NSLAB 2.995 | 7.7465 / 4.1952 / 2.9948 | VERIFIED |
| 301 | rind/smear 1.837, starters 1.404, staphylococci 0.843 | 1.8373 / 1.4036 / 0.8432 | VERIFIED |
| 301 | per SGB: starters 0.175, NSLAB 0.051 highest | 1.4036/8 = 0.1754; 2.9948/59 = 0.0508; next is Staph 0.0402 | VERIFIED |
| 301 | ungrouped 53.4 % of features, 0.025 per SGB | 313/586 = 53.4 %; 0.0247 | VERIFIED |
| 185 | "five dairy functional guilds plus ungrouped" | 6 guild labels incl. "Other" | VERIFIED |

### 3.6 Biomarkers (l.303)

| line | claim | source | verdict |
|---|---|---|---|
| 303 | 10 mixed studies; unit = (study, product key, label) | `MIXED_STUDIES` reset at runtime to the 10 two-class studies; code counts a key once per label | VERIFIED |
| 303 | *L. delbrueckii* rank 1, SHAP 0.455; 47.3 vs 44.3 %; 5/10 vs 5/10 | 0.4554; 0.4732/0.4431; 5/5 | VERIFIED |
| 303 | *L. paracasei* rank 2, SHAP 0.339; 75.6 vs 61.4 %; 5/10 vs 2/10 | 0.3392; 0.7559/0.6140; 5/2 | VERIFIED |
| 303 | *Leuc. mesenteroides* rank 3, SHAP 0.329; 59.1 vs 41.9 %; 6/10 vs 3/10 | 0.3290; 0.5915/0.4193; 6/3 | VERIFIED |
| 303 | NSLAB: *E. faecalis* 8/10 vs 0/10; 35.5 vs 12.1 % | guild NSLAB; 8/0; 0.3550/0.1209 | VERIFIED |
| 303 | *Limosilactobacillus fermentum* 5/10 vs 0/10; 20.9 vs 1.5 % | 5/0; 0.2089/0.01455 (1.45 → 1.5) | VERIFIED |
| 303 | *Lacticaseibacillus casei* rank 16; 4/10 vs 0/10; 15.3 vs 1.0 % | rank 16; 4/0; 0.1526/0.0100 | VERIFIED |
| 303 | *Lacticaseibacillus rhamnosus* rank 27; 5/10 vs 0/10; 27.4 vs 9.9 % | rank 27; 5/0; 0.2741/0.0994 | VERIFIED |
| 303 | *Thermus thermophilus* rank 12; LGO coef −0.275 ± 0.200 SD | rank 12; −0.27547 ± 0.19999 | VERIFIED |
| 303 | detected in 48 pasteurized and 19 raw profiles | 0.19512 × 246 = 48; 0.02896 × 656 = 19 | VERIFIED |
| 303 | Quigley cohort contributed 10 of the 48 | QuigleyL_2016: 10 pasteurized samples, prevalence 1.0 | VERIFIED (count; see UNVERIFIABLE note on the descriptor) |
| 303 | *T. thermophilus* tied 2/10 vs 2/10 in mixed studies | 2/2 | VERIFIED |
| 303 | 14 matched cells | `n_mixed_cells` 14; 14 cells with n_pairs > 0 | VERIFIED |
| 303 | 1,868 raw × pasteurized product pairs, 83.9 % from GardonH_2025 | Σ n_raw_prod × n_past_prod = 1,868; GardonH 98 × 16 = 1,568 → 83.94 % | VERIFIED |
| 303 | 9 of 12 tracked taxa kept direction | Recomputed vs 10-study mean differences: 9 match (see side note) | VERIFIED |
| 303 | *E. faecalis* +0.589 (8/0 cells); *L. paracasei* +0.404 (7/2) shifted most | 0.58887 (8/0); 0.40418 (7/2); next is *L. rhamnosus* +0.231 | VERIFIED |
| 303 | *L. delbrueckii* reversed (−0.041, 3/5 cells) | −0.04069; 3/5; mixed +0.030 | VERIFIED |
| 303 | *T. thermophilus* zero net weighted difference (1/2 cells) | 0.0; 1/2 | VERIFIED |
| 303 | *S. raffinosi* absent from all 14 cells | units_present 0, cells 0/0 | VERIFIED |
| 303 | weighting is product-pair based | `run_side_a_v5.py`: w = len(r_keys) × len(p_keys) | VERIFIED |
| 333 | 1,664 of 2,901 sample pairs; 1,568 of 1,868 product pairs | cell CSV | VERIFIED |
| 249 | 216 product units [149 raw, 67 past.] | Σ over 14 cells: 149 + 67 | VERIFIED |
| 345, 362 | *E. faecalis* 8/10 studies, 8/0 cells; *L. paracasei* +0.404, 7/2; *S. raffinosi* 0/10 vs 1/10 | same sources | VERIFIED |

### Taxonomy and biology in l.263–326

| line | claim | source | verdict |
|---|---|---|---|
| 303 | *Thermus thermophilus* is genus *Thermus*, not *Streptococcus thermophilus* | SGB17566 `p__Deinococcota|c__Deinococci|o__Thermales|f__Thermaceae|g__Thermus`; *S. thermophilus* is SGB8002 (rank 61, starter, masked) | VERIFIED |
| 303 | *T. thermophilus* linked to pink defect (Quigley2016) | Quigley et al. 2016 *mSystems* 1(3):e00023-16: *Thermus* more abundant in defective cheese; *T. thermophilus* isolate reproduced the defect. The bib entry is correct. | VERIFIED |
| 303 | Current Lactobacillaceae names: *Lacticaseibacillus paracasei/casei/rhamnosus*, *Limosilactobacillus fermentum*, *Schleiferilactobacillus harbinensis*, *Lactiplantibacillus paraplantarum*; *Lactobacillus delbrueckii* and *L. helveticus* stay in *Lactobacillus* | Zheng et al. 2020 reclassification | VERIFIED |
| 308, 314 | *Lactococcus cremoris* at species rank | Li et al. 2021 elevation | VERIFIED |
| 303, 308 | *Streptococcus raffinosi* | LPSN: validly published 2024 (Nguyen et al., *IJSEM* 74), from human breast milk; nearest relatives *S. salivarius*/*S. thermophilus*. The supplementary note "described from human milk (Nguyen et al., 2024)" is also correct. | VERIFIED |
| 303 | *E. faecalis* grouped as NSLAB | Code puts `s__Enterococcus_` in NSLAB; enterococci are routinely treated as raw-milk NSLAB/adventitious LAB | VERIFIED (accepted convention) |
| 303 | *Leuconostoc mesenteroides* "leaned toward raw milk" and is not marked as starter | guild Starters but `is_starter_masked_ctrl` False; Fig. 5B and 6 do not tag it [starter] | VERIFIED (consistent) |

### Fig. 5 and Fig. 6 captions (l.308, l.314)

| line | claim | source | verdict |
|---|---|---|---|
| 308 | (A) 586 SGBs; n per guild; kit-risk shown where non-zero | F5A n = 313 (12 kit), 134 (11 kit), 59, 51, 8, 21; matches guild CSV | VERIFIED (except the Salter wording, see MISMATCH) |
| 308 | (B) top 16 SHAP-ranked SGBs, LGO mean ± SD, same-sign study counts of 10; (starter) = masked | F5B: 16 rows in SHAP order; counts match `mixed_studies_raw_gt_past`/`past_gt_raw` by coefficient sign; [starter] on *L. delbrueckii*, *L. cremoris*, *L. helveticus*, which are all masked | VERIFIED |
| 308 | (C) product-pair-weighted diff in 14 cells; *S. raffinosi* not shown | F5C: 11 taxa, values and cell counts match `a_taxa_within_cell_v5.csv`; axis says 1,868 product pairs | VERIFIED |
| 314 | top 16 + *S. harbinensis* + *L. rhamnosus*; 10 mixed studies, n = 640 | F6: 18 rows; OOF mixed-study samples = 640 (466 raw / 174 past.) | VERIFIED |
| 314 | study labels = raw/past. keys; hatching < 5 keys; clip ±75; right columns = mixed counts and 14-cell Δ; "---" not tracked | F6 matches, e.g., GardonH 110/16 (126 keys); 14-cell Δ column equals S3C | VERIFIED |

### 3.7 PCA (l.319) and Fig. 7 caption (l.324)

| line | claim | source | verdict |
|---|---|---|---|
| 319 | lab group explained 54.4 % of PC1 | F7A box "Lab R²: PC1 = 54.4 %" | VERIFIED |
| 319 | PC1 = 11.9 % of CLR variance | F7A axis "PC1 (11.9 % variance)" | VERIFIED |
| 319 | curd technology and starter each ≈ 41 % | F7D: 41, 41 | VERIFIED |
| 319 | milk 3.1 % / 4.2 % of PC1/PC2; max 18.7 % at PC3 | F7D: 3, 4, 19 (max, PC3) | VERIFIED to the integer (see UNVERIFIABLE) |
| 319 | richness 39.2 % and 35.4 % of PC3 and PC4 | F7D: 39, 35 | VERIFIED to the integer |
| 319 | centering removes between-study differences | F7B box "Lab R² = 0.0 %"; code subtracts each study's mean | VERIFIED |
| 319 | mixed n = 640; milk 0.6–5.3 % of first three PCs after centering | F7B box "0.6 %/1.0 %/5.3 %"; code `a_milk_r2_1..3` on `is_mixed` | VERIFIED |
| 319 | raw and pasteurized ellipses overlap | F7B | VERIFIED |
| 324 | circles raw, triangles past.; 1-SD ellipses around mixed-study class means; one-way R² and richness squared correlation | F7 legend; `draw_cov_ellipse(n_std=1.0)`; `one_way_r2`, `corrcoef**2` | VERIFIED |
| 333 | "laboratory group explained 54.4 % … milk treatment explained 3.1 %" | same | VERIFIED (to figure precision) |
