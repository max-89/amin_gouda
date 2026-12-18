# Fact-check A: front matter, Abstract, Introduction, Materials and methods (manuscript_ijfm_cas_sc.tex lines 1-186)

The manuscript was not edited. Ground truth used: results_v5/{side_a_v5_summary.json, run_v5.log (stage 1), run_v5_stage2.log (stage 2, n_boot = 10,000, n_perm = 200), phase1_v3_results.json, phase1_conformal_v3.csv, phase1_facoltative_v3.csv, study_label_audit_20studies.csv, oof/*.csv}, label_overrides/v5_label_overrides.csv, paper_v7.2/tables/T1 and T2, scripts/run_phase1_v5.py, run_side_a_v5.py, build_v5_overrides.py, patch_v4_to_v5.py, paper_v7.2/scripts/rebuild_p1_p2_p4_p5_190mm.py (PCA).
Recomputations from the OOF CSVs (pandas/sklearn): N, raw/past and key counts, the 77 opt-therm profiles, dual-label keys, technology-spanning keys, core/rind shared keys, within-study pairs and the UNINA share, and the product-unit-averaged AUROC.
Raw cFMD sample metadata (cFMD_v1.3.2.zip, cFMD_metadata.tsv) is **not in the repo**, so per-study milk species and some exclusion breakdowns cannot be recomputed.

## Summary counts
| Verdict | Count |
|---|---|
| MISMATCH | 2 |
| WORDING-overclaims | 4 |
| VERIFIED | 89 rows (several rows bundle a table column or multiple numbers) |
| UNVERIFIABLE-no-source | 9 rows (incl. one grouped row of Introduction literature numbers) |

## 1. MISMATCH and WORDING-overclaims

| line | claim (verbatim snippet) | source checked | verdict | correct value + suggested exact replacement |
|---|---|---|---|---|
| 140 | "Tier 1B tested two-way transfer between UNINA and non-UNINA laboratories (\textit{n} = 529)." | run_phase1_v5.py L1785-1816 (Tier 1B masks); run_v5_stage2.log (`Tier1B_UNINA_to_NonUNINA_Mixed n=315`, `Tier1B_NonUNINA_to_UNINA_Mixed n=325`) | **MISMATCH** | 529 is only the size of the non-UNINA *training* pool for one direction. The code trains on all UNINA (373) and tests on non-UNINA mixed studies (315), then trains on all non-UNINA (529) and tests on UNINA mixed studies (325). Results (L211) report n = 315 and n = 325. Replace with: "Tier 1B tested two-way transfer between UNINA (\textit{n} = 373) and non-UNINA (\textit{n} = 529) laboratories, scoring the mixed studies of the held-out side (\textit{n} = 315 non-UNINA; \textit{n} = 325 UNINA)." |
| 185 | "Analyses ran in Python 3.12 with scikit-learn, ..." | run_v5.log and run_v5_stage2.log (the SHAP warning path is `/usr/local/lib/python3.13/dist-packages/shap/...`) | **MISMATCH** | The Colab run that produced all results_v5 numbers used Python 3.13. Replace with "Analyses ran in Python 3.13 (Google Colab) with ...". If figures or PCA ran locally under 3.12, say both. The package-version placeholder "[AUTHORS: insert package versions]" also still needs filling. |
| 47 | "cleared the unconditional permutation null (0.507, \textit{p} = 0.005)" | run_phase1_v5.py `_permute_labels_v3` (shuffles (product key, label) clusters **within each study**); phase1_v3_results.json `perm_unit = product_cluster_within_study` | WORDING-overclaims (minor) | The number is right (0.5074, p = 0.004975). However, this null is study-stratified, not unconditional. Methods L171 calls it "within-study permutations". Suggest: "cleared the study-stratified permutation null (0.507, \textit{p} = 0.005)". If the term is kept for contrast with the recipe-matched null, Results L247 already says "unconditional within-study". |
| 81 | "and 200 optional-heat-treatment PDO cheeses" | phase1_facoltative_v3.csv (200 rows; 72 distinct study × commercial_name products) | WORDING-overclaims | These are 200 profiles (samples) from 72 named products, not 200 cheeses. Replace with: "and 200 optional-heat-treatment PDO cheese profiles". |
| 93 | "whereas BioSample metadata separated raw-milk Cheese C (6 profiles) from pasteurized Cheeses A and B" | build_v5_overrides.py step 2: BioSample attribute `Cheese` gives only A/B/C, and the heat treatment is hard-coded "A/B=Yes, C=No per Saak et al. 2023"; override `label_source = "Saak et al. 2023 + PRJNA778418 Cheese=C"` | WORDING-overclaims (minor) | In the code, BioSample supplies cheese identity and the source paper supplies treatment. Suggest: "whereas BioSample cheese identifiers, matched to treatments in the source paper, separated raw-milk Cheese C (6 profiles) from pasteurized Cheeses A and B (12 profiles; ...)". |
| 185 | "using random seed 42 (conformal splits used seeds 42--46, and 142--146 ...)" | run_phase1_v5.py `_permute_labels_v3` rng = 1000+seed; run_side_a_v5.py base seed 20261129+i | WORDING (minor, completeness) | Model fitting, CV and bootstrap use seed 42. The permutation RNGs use other seeds. Optional addition: "...; permutation replicates used seeds 1000+i (within-study) and 20261129+i (recipe-matched)". |

## 2. VERIFIED claims

| line | claim (verbatim snippet) | source checked | verdict | note |
|---|---|---|---|---|
| 47 | "curated 902 public cheese metagenomes (22 studies, 18 laboratory groups) from curatedFoodMetagenomicData v1.3.2" | run_v5_stage2.log `Strict N=902 ... studies=22, labs=18`; oof_Tier2B_LGO.csv | VERIFIED | |
| 47 | "checks of four cohorts recovered two mixed-milk studies and corrected 22 mislabeled raw samples" | v5_label_overrides.csv: 2 add studies (Gardon, SantAnna); relabel raw = 16 Falardeau + 6 Saak = 22 | VERIFIED | |
| 47 | "raising mixed-milk laboratories from 3 to 7" | v4 MIXED_STUDIES (4 UNINA + Walsh + Wolfe = 3 labs); phase1_v3_results.json n_mixed_labs = 7 | VERIFIED | |
| 47 | "Under 18-group ... LGO ... CLR ... within-study AUROC of 0.748" | stage2 log Tier2B_LGO clr_ws = 0.7483 | VERIFIED | |
| 47 | "Fixed-regularization CLR (0.737)" | side_a_v5_summary.json within_study = 0.73660 | VERIFIED | |
| 47 | "(0.507, p = 0.005)" | phase1_v3_results.json null mean 0.50741, p = 0.004975 | VERIFIED | |
| 47 | "study-, technology-, and starter-matched null (0.592, p = 0.001" | side_a: null_mean 0.59222, p = 0.000999 | VERIFIED | |
| 47 | "0.716 inside 14 matched cells, p = 0.002" | side_a: within_cell_all 0.71630, k = 14, p = 0.001998 | VERIFIED | |
| 47 | "0.623 inside 8 complete-metadata cells, p = 0.142" | side_a: 0.62325, k = 8, p = 0.14186 | VERIFIED | |
| 47 | "inflated the pooled null to 0.682" | phase1_v3_results.json Bio_CLR_pooled_null_mean = 0.68178 (200-perm null) | VERIFIED | The recipe-matched pooled null is 0.715, but the sentence follows the unconditional null, so this is consistent. |
| 47 | "(n = 445), CLR outperformed recipes under LGO (0.773 vs. 0.604)" | stage2 Tier2A_CompleteMetadata_LeaveLabOut clr_ws 0.7732, recipe_ws 0.6043 | VERIFIED | |
| 47 | "kept positive recipe weights in every LGO fold" | phase1_v3_results.json stack_weights_lgo: w_meta > 0 in 18/18 folds (min 0.295) | VERIFIED | |
| 47 | "(0.829 vs. 0.746 recipe, Holm p = 0.127)" | stage2 Holm table: 0.829027 / 0.745779, p_holm 0.127187 | VERIFIED | |
| 47 | "UNINA to non-UNINA ... (0.856 vs. 0.696, Holm p = 0.001)" | stage2 Holm: 0.855650 / 0.695904, p_holm 0.0012 | VERIFIED | |
| 47 | "CLR scored 0.514--0.641 in three of seven unseen laboratories" | run_v5.log RE_LGO_MixedLabs bio_only: Saak 0.5139, Walsh 0.5775, Falardeau 0.6406 (others 0.81-0.94) | VERIFIED | |
| 47 | "I^2 = 80.6%; Hartung--Knapp p = 0.072" | stage2 RE_LGO_MixedLabs I2 = 80.576, p_hksj = 0.07186 | VERIFIED | |
| 47 | "calling 34 of 78 pasteurized-declared PDO profiles from training laboratories raw" | phase1_facoltative_v3.csv LeaveLabOut × Pasteurized: CERTIFY_RAW 34 / 78 | VERIFIED | |
| 81 | "cFMD v1.3.2 ... audited four cohorts against BioSample records and source papers" | overrides (4 studies) | VERIFIED | |
| 81 | "seven unseen mixed laboratories" | n_mixed_labs = 7 | VERIFIED | |
| 87 | "Checking four cohorts (238 profiles)" | v5_label_overrides.csv 238 rows (164 add + 74 relabel) | VERIFIED | |
| 87 | "Heat-treatment labels of the other 18 studies were taken from cFMD as published" | 22 − 4 = 18; overrides touch only 4 studies | VERIFIED | |
| 90 | "Added 132 binary cheese profiles ..., excluding 9 milk, 2 thermized, and 1 unspecified sample" | build_v5_overrides.py: asserts 144 Gardon rows; exclusion classes milk/thermized/unspecified; 132 rows written | VERIFIED (total); breakdown 9/2/1 from code logic, not a saved log | 144 − 132 = 12 = 9 + 2 + 1, consistent |
| 90 | "(starter culture unreported)" | overrides Gardon starter blank | VERIFIED | |
| 91 | "Added all 32 cFMD cheese profiles spanning raw-milk cheeses C and W and pasteurized cheese P" | overrides: Alpine_C 13, Alpine_W 11 raw; Pasteurized_P 8 | VERIFIED | |
| 91 | "with curd technology and starter culture unreported" | overrides blank | VERIFIED | |
| 91 | "Two raw cheese C profiles (SRR30729946 and SRR30729963) ... both were kept, under one product key" | overrides: both present, both Alpine_C, subtype raw_milk_C_core_day_2 | VERIFIED (kept, one key) | BioSample ID: see section 3 |
| 92 | "labeled all 56 records as pasteurized ... relabeled 16 records (4 cheeses) as raw milk while retaining 40 pasteurized records (11 cheeses) across 15 cow-milk, uncooked, selected-starter product keys" | overrides Falardeau: No 16 (4 names), Yes 40 (11 names), Cow/Uncooked/Selected; build script asserts 56 | VERIFIED | "all 56 labeled pasteurized" is implied by override action=relabel. The pre-override cFMD labels cannot be read here. |
| 93 | "labeled all 18 records as pasteurized ... Cheese C (6 profiles) ... A and B (12 profiles; curd technology and starter unreported)" | overrides Saak: Cheese_C No 6; A/B Yes 12; tech/starter blank | VERIFIED (counts) | Wording note in section 1 |
| 96 | "Starting from 954 binary candidates and 201 optional-heat-treatment PDO records" | log `n_strict_raw_pasteurization_yes_no: 954`; Facoltative matched 200 + 1 unmatched | VERIFIED | |
| 96 | "200 PDO profiles ... (103 raw- and 97 pasteurized-declared; ... FFOOD_293 lacked a profile)" | facoltative csv Raw 103 / Pasteurized 97; log Unmatched fac FFOOD_293 Taleggio | VERIFIED | |
| 96 | "excluded all 36 PfeferT_xxxx profiles (PRJNA430402)" | log n_excluded_pfefer = 36 | VERIFIED (count) | |
| 96 | "excluded 13 raw-labeled sub-pasteurization thermized profiles" | log n_excluded_thermisation_yes = 13 | VERIFIED (total) | 12/1 split: see section 3 |
| 96 | "3 unmatched CM_UNINA_FFOOD records (FFOOD_301, 303, 305)" | log Unmatched strict (3) | VERIFIED | 954 − 36 − 13 − 3 = 902 ✓ |
| 98 | "N = 902 (656 raw milk, 246 pasteurized milk) ... 22 studies, 18 laboratory groups, and 552 product keys" | log; oof LGO recomputed | VERIFIED | |
| 98 | "2,822 union SGB features, 1,406 non-zero" | log sgbs_union = 2822, nonzero_strict = 1406 | VERIFIED | |
| 98 | "merged into one UNINA laboratory group (n = 373)" | 119 + 99 + 56 + 51 + 48 = 373; UNINA_STUDIES set of 5 | VERIFIED | |
| 98 | "falling back to sample ID for 207 unnamed records" | prod_key = commercial_name.fillna(sample_id); audit n_missing_commercial_name sum = 207 | VERIFIED | |
| 98 | "Two keys (CM_UNINA_FFOOD Asiago and WolfeBE_2014 Jasper_Hill_Farm) included both raw and pasteurized" | oof LGO: exactly these 2 keys with both labels | VERIFIED | |
| 101-131 | Table 1 per-study Raw / Past. / n / Keys (no name) / Lab group, all 22 rows and the total row | study_label_audit_20studies.csv; T1 CSV | VERIFIED (all 22 rows match) | |
| 106-131 | Table 1 "Opt. therm." column (CM 10, UNINA_SM 3, MASTER1 13, DeFilippis 3, MASTER2 48; total 77; all raw) | oof LGO thermisation == Facoltative, all y_raw = 1 | VERIFIED | |
| 106-131 | Table 1 "Curd technology" column (all 22 rows) | audit csv `technologies` | VERIFIED | |
| 108-117 | Table 1 milk species for GardonH (Cow, Goat, Sheep), FalardeauJ, SantAnnaMF, SaakC (Cow) | overrides milk_source | VERIFIED | Other studies: see section 3 |
| 131 | "5 species + mixed", "4 technologies + Unrep." | cow, goat, sheep, water buffalo, yak; Cooked/Pasta filata/Semi-cooked/Uncooked | VERIFIED | |
| 140 | "Tier 1A ... up to five folds, capped by the number of minority-class keys" | run_phase1_v5.py n_sp = min(5, n_raw, n_past, keys_raw, keys_past); log folds CM 3, Falardeau 4, MASTER1 2, Walsh 2 | VERIFIED | |
| 140 | "Three studies (UNINA_SM_2025, DeFilippisF_xxxx, WolfeBE_2014) served as confirmatory ... five other mixed studies and pooled 10-study CV were exploratory" | POWERED_MIXED_STUDIES; Tier1A units for 8 studies; Pooled5Fold n = 640 = 10 mixed studies | VERIFIED | |
| 140 | "SantAnnaMF_2025 and SaakC_2023 (one minority-class key each) were omitted" | audit: SantAnna past keys 1, Saak raw keys 1; no Tier1A unit in log | VERIFIED | |
| 140 | "MASTER_WP4_UNINA_1 and WalshAM_2020 lacked two-class inner splits in both folds ...; mixed-study stacking rows ... repeat the equal-weight fallback" | run_v5.log `folds=2 no_learned_stacker=2 stack_left_nan=2`; code fallback; T2 StackMixedOnly == EqualLogit for both | VERIFIED | |
| 140 | "selected starters in non-cooked curds (n = 168) or complete metadata (n = 445)" | log Tier2A n = 168 (Selected × {Uncooked, Semicooked}), n = 445 | VERIFIED | |
| 140 | "18-group LGO, per-laboratory LGO across the 7 mixed laboratories, 22-study LOSO, and LGO excluding optional thermization (n = 825)" | log folds = 18, LOSO folds = 22; NoThermFac n = 825 = 902 − 77 | VERIFIED | |
| 140 | "core-versus-rind transfer (n = 623 core vs. 218 rind)" | log Tier3 core_to_rind n = 218 (rind test), rind_to_core n = 623 | VERIFIED | |
| 140 | "10 mixed studies spanned 7 mixed laboratories, with UNINA contributing 48.0% of all 6,811 within-study pairs" | recomputed Σ n_raw·n_past = 6,811; UNINA 3,271/6,811 = 48.03% | VERIFIED | |
| 142 | "study-centered sensitivity ... centers each held-out study with n ≥ 5 on its own mean profile" | `symmetric_study_center_sensitivity(min_n=5)` | VERIFIED | |
| 142 | "No product key spanned cross-validation or LGO partitions" | StratifiedGroupKFold on prod_key; LGO on lab_group (keys nested in study) | VERIFIED | |
| 142 | "Conformal random splits, permutations, and biomarker counts indexed the two dual-label keys by (study, product key, label)" | `stratified_product_split` groups by (dataset, pasteurization) then key; perm key (pk, y); biomarker per label | VERIFIED | |
| 142 | "6 product keys spanned technologies" | oof LGO: 6 keys with >1 technology | VERIFIED | |
| 142 | "core-versus-rind transfer shared 10 product keys" | oof Tier3 files: 10 shared prod_keys | VERIFIED | |
| 146 | Recipe-only features: "one-hot curd technology, starter type, milk species, cheese part, and missingness flags for technology and starter" | `make_meta_features` | VERIFIED | |
| 146 | Sequencing-protocol features: "DNA extraction kit, sequencing platform, read depth, median read length, and two missingness flags" | `make_tech_features` (log1p reads) | VERIFIED | |
| 146 | "C ... over {0.01, 0.05, 0.2, 1.0} by up to 3-fold stratified group CV on pooled inner AUROC" | C_GRID_DEFAULT; `fit_tuned_logreg` n_sp = min(3, ...), pooled OOF AUROC | VERIFIED | |
| 148 | "retained SGBs detected in ≥ 2 training samples ... pseudocount ε = 10^-4 on 0--100% abundances ... binary detection (> 0)" | FoldCLRTransform(min_prev=2, pseudocount=1e-4) on raw MetaPhlAn %; FoldPATransform > 0 | VERIFIED | |
| 148 | "Four exploratory fixed-hyperparameter tree ensembles (RF, HGB, XGBoost, LightGBM) combined CLR and binary features for SGBs present in ≥ 5 training samples" | fit_predict_fold §6: min_prev=5, hstack CLR + PA, fixed params | VERIFIED | |
| 151 | Eq. CLR definition | `_clr` | VERIFIED | |
| 154 | "masked five canonical starter SGBs" | STARTER_SPECIES (5); log "Starter masked SGBs: 5" | VERIFIED | |
| 154 | "Four logit-level fusion combiners ... clip(p, 10^-4, 1 − 10^-4)" | clip_logit eps = 1e-4; EqualLogit, Stack, StackMixedOnly, Stack_PA | VERIFIED | |
| 157 | Eq. fusion: 0.5/0.5 EqLogit; stacking form | code | VERIFIED | |
| 160 | "Learned stacking ... balanced logistic weights (C = 1.0) on up to 5-fold inner logits while reusing outer C" | st_clr C = 1.0, n_splits = min(5, ...), c_meta/c_clr reused | VERIFIED | |
| 160 | "mixed-study stacking (mixed-class training studies only), presence/absence stacking, concatenated features" | code §8-9 | VERIFIED | |
| 164 | "pair-weighted within-study AUROC ... weighted by each study's raw--pasteurized pair count" | stratified_within_study_auroc; bootstrap w = n1·n0 | VERIFIED | |
| 164 | "a sensitivity analysis averaged predictions per product unit (study, product key, label)" | not in run_phase1_v5.py; recomputed from oof_Tier2B_LGO.csv: unit-averaged CLR within-study 0.7533 (Discussion L354 says 0.753) | VERIFIED by recomputation | The generating script is not in the repo |
| 164 | "B = 10,000 (learned stacking) or B = 2,000 (diagnostic fusion arms)" | `nb = args.n_boot if Stack else min(2000, n_boot)`; stage2 n_boot = 10000 | VERIFIED | |
| 168 | p_boot = min(1, 2(k+1)/(B_eff+1)), k = smaller tail count | `stratified_product_bootstrap_delta` | VERIFIED | |
| 171 | "six Holm--Bonferroni confirmatory contrasts: UNINA_SM_2025, DeFilippisF_xxxx, WolfeBE_2014, 18-group LGO, UNINA to other labs, and other labs to UNINA" | stage2 log Holm family m = 6 | VERIFIED | |
| 171 | "k = 7 held-out mixed laboratories (primary) and k = 10 mixed studies (secondary) used DerSimonian--Laird τ² with HKSJ t-intervals" | `dersimonian_laird_re_meta`; RE_LGO_MixedLabs k = 7, AllMixed k = 10 | VERIFIED | Code also floors per-study SE at 0.01, which Methods does not mention (optional) |
| 171 | "Within-study permutations (200 replicates across 18-group LGO) evaluated CLR (C = 0.05), recipe-only (C = 1.0), and learned stacking under identical fixed-C pipelines" | `fixed_pipeline_eval`; n_perm = 200 | VERIFIED | |
| 171 | "A 1,000-replicate conditional permutation under the fixed-C LGO CLR pipeline shuffled product labels strictly inside cells sharing study, curd technology, and starter culture code" | run_side_a_v5.py cells = study\|tech\|starter, (pk, y) clusters, C = 0.05; n_perm = 1000 | VERIFIED | |
| 171 | "an unreported technology or starter formed its own code"; "did not match milk species or cheese part" | `__MISSING__` treated as a level; cells exclude milk/part | VERIFIED | |
| 171 | "within-cell taxon prevalence shifts, computed from any detection per product unit and weighted by raw × pasteurized product pairs" | run_side_a_v5.py w = len(r_keys)·len(p_keys) | VERIFIED | |
| 175 | "α ∈ {0.05, 0.10} ... (56/22/22 nominal inside UNINA)" | 0.22 test, then 0.28 cal of the remainder → 56.2/21.8/22 | VERIFIED | |
| 175 | "Laboratory ... and technology shifts used 65/35 and 70/30 splits ... five product-stratified random seeds ... (36 configurations ...)" | cal_frac 0.35 / 0.30; seeds 42-46; conformal csv 36 rows (9 splits × 2 models × 2 α) | VERIFIED | |
| 175 | "s_i = 1 − p̂_i (raw) and p̂_i (pasteurized)" + Eq. quantile | `mondrian_conformal_exact` | VERIFIED | |
| 181 | "thresholds exceeding level 1 were set to +∞"; "NumPy's 'higher' quantile rule adds one conservative calibration rank whenever the target rank is below the class size" | code; numpy 'higher' at q = r/n returns 0-indexed r, i.e. the (r+1)-th order statistic, when r < n | VERIFIED | |
| 181 | "8 pasteurized products gave 8--15 scores per split" | recomputed split rule: in-UNINA cal pasteurized keys = 1 + 5 + 0 + 2 = 8; mean n_cal_past = 10.2 | VERIFIED (8 products, mean 10.2) | The per-seed 8-15 range is not saved |
| 181 | "200 optional-treatment PDO samples were scored at α = 0.10 with their own laboratory group held out (75/25 train/calibration split ...)" | facoltative suite: cal_frac 0.25, α 0.90 quantile, lab_group held out | VERIFIED | |
| 185 | "All 586 SGBs present in ≥ 5 strict samples ... five dairy functional guilds plus ungrouped ... exact linear SHAP ... full-cohort CLR fit (C = 0.05)" | log kept_sgbs = 586; FoldCLRTransform(min_prev=5); `assign_dairy_guild` (5 guilds + Other); exact_lin_shap | VERIFIED | |
| 185 | "Mean LGO coefficients averaged the folds in which an SGB passed the training prevalence filter" | sgb_to_lgo_coefs loop | VERIFIED | |
| 185 | "flagged against Salter2014, excluding genus Thermus" | KIT_CONTAMINANT_GENERA (11 genera, no Thermus; removed in patch_v4_to_v5.py) | VERIFIED | |
| 185 | "per-study product prevalences ... across the 10 mixed studies" | MIXED_STUDIES rebuilt dynamically (10) | VERIFIED | |
| 185 | PCA on "unscaled CLR profiles ... pseudocount 10^-4, before and after label-free per-study centering"; one-way R² | rebuild_p1_p2_p4_p5_190mm.py make_p1 | VERIFIED (method) | The script computes milk-treatment R² on mixed studies only and lab R² on before-centering PCs; the Methods sentence is generic |
| 185 | "conformal splits used seeds 42--46, and 142--146 for the within-UNINA calibration split" | seeds [42..46]; seed + 100 | VERIFIED | |

## 3. UNVERIFIABLE-no-source (data not in repo)

| line | claim | why |
|---|---|---|
| 91 | "separate sequencing runs of one BioSample (SAMN43831278)" | No BioSample/SRA run table in the repo. The two runs share cFMD subtype `raw_milk_C_core_day_2`, which is consistent. |
| 96 | "(12 MASTER_WP4_UNINA_2, 1 WolfeBE_2014)" split of the 13 thermized | The log has only the total of 13. Per-study raw metadata is absent. |
| 96 | "A fifth candidate (BuzzancaD_2024, PRJNA1160470) was excluded ..." | No script or log artifact. |
| 90 | "from MetaPDOcheese" (project name) | Not in repo metadata. |
| 109-130 | Table 1 milk species for the 18 non-audited studies (e.g., CM_UNINA_FFOOD "Cow, Mixed, Sheep"; TEAGASC "Water buffalo"; YangC "Cow, Yak") | cFMD sample metadata not in repo. |
| 135 | "Walsh2020 additionally describe cow, goat, and sheep milk" | Literature. |
| 185 | "947 SGBs detected in at least two samples" (PCA) | The PCA script computes this (≥ 2 samples), but no saved count. Needs X_strict from cFMD zip. |
| 185 | "[AUTHORS: insert package versions]" | Placeholder, still unresolved. The email placeholder at L38 is also unresolved. |
| 69-77 | Literature numbers (350 mU/L; 10 mU/g; < 300 and 3×10^5 mU/kg; 80 °C, 3.07 and 111 mU/g, 90 °C; 180 days; 137 rinds; 322 profiles; 824 profiles; 55.6%; 1.8%) | External literature, outside this repo. Needs a citation-level check (separate task). |

## Internal-consistency checks (all pass)
- Abstract numbers vs Results: 0.748/0.7483, 0.737/0.7366, 0.507/0.5074, 0.682/0.6818, 0.592/0.5922, 0.716, 0.623, 0.773/0.604, 0.829/0.746 Holm 0.127, 0.856/0.696 Holm 0.0012, I² 80.6%, HK p 0.072, 34/78. All match the logs and the Results text.
- n = 825 = 902 − 77 opt-therm; 373 + 529 = 902; 315 + 325 = 640 = pooled 10-study CV n.
- 954 − 36 − 13 − 3 = 902; 201 − 1 = 200 = 103 + 97.
- Holm step-down: 0.0002×6 = 0.0012; 0.0234×5 = 0.117; 0.0318×4 = 0.127 ✓.
