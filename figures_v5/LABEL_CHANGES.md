# Label changes, figures_v5 vs figures_v3

Script: scripts/generate_paper_figures_v5.py (copy of v3; only label text, helper name dicts and output folders differ).
Format: figure | old -> new. Line breaks inside a label are shown as ' / '. Data, numbers and plot geometry are unchanged.

## F1
- F1 | Study labels (panel A): suffix (Mix) -> (mixed); (1-Cls) -> (single-class); DeFilippisF_xxxx -> De Filippis dataset
- F1 | Raw (No)  ->  Raw milk
- F1 | Pasteurized (Yes)  ->  Pasteurized milk
- F1 | Missing  ->  Not reported
- F1 | Technology axis (panel B): Missing  ->  Not reported; Semicooked  ->  Semi-cooked (other names only lose the underscore)
- F1 | B. Raw-Milk % by Starter x Technology  ->  B. Raw-milk share by starter and curd technology
- F1 | Proportion Raw  ->  Proportion of raw-milk samples
- F1 | Technical Gauge (Kit/Plat/Reads)  ->  Sequencing-protocol model (kit, platform, reads)
- F1 | Declared Metadata Gauge  ->  Recipe-only model
- F1 | Bio CLR-LogReg Alone  ->  CLR logistic regression
- F1 | All 6 Mixed / (5-Fold CV)  ->  Six mixed studies / (pooled CV)
- F1 | LGO / (Pooled)  ->  LGO / (pooled)
- F1 | LGO / (Within-Study)  ->  LGO / (within-study)
- F1 | Selected / Non-Cook (CV)  ->  Selected / non-cooked / (CV)
- F1 | C. Metadata & Technical Confound Gauges  ->  C. Recipe and sequencing-protocol confound models
- F1 | Figure 1. Cohort Structure, Recipe/Lab Confounding, and Within- vs. Cross-Study Gauges (cFMD v1.3.2)  ->  Figure 1. Cohort structure, recipe and laboratory confounding, and within- versus cross-study performance / (curatedFoodMetagenomicData [cFMD] v1.3.2; LGO = leave-one-laboratory-group-out)
- F1 | A. Study Composition & Class Imbalance  ->  A. Study composition and class imbalance

## F2
- F2 | Tier 1A: UNINA_SM_2025 (CV)  ->  Within-study CV: UNINA_SM_2025
- F2 | Tier 1A: DeFilippisF_xxxx (CV)  ->  Within-study CV: De Filippis dataset
- F2 | Tier 1A: WolfeBE_2014 (CV)  ->  Within-study CV: WolfeBE_2014
- F2 | Tier 1B: UNINA -> Non-UNINA (WS)  ->  Naples group → other labs (within-study)
- F2 | Tier 1B: Non-UNINA -> UNINA (WS)  ->  Other labs → Naples group (within-study)
- F2 | Tier 2B: LGO Within-Study 6-Mixed  ->  LGO, within-study (6 mixed studies)
- F2 | Tier 2B: LGO Pooled (Inflated Ref.)  ->  LGO, pooled (inflated reference)
- F2 | LGO in DeFilippisF_xxxx  ->  LGO in De Filippis dataset
- F2 | RE Meta (6 Mixed LGO, I2={..}%)  ->  Random-effects meta-analysis / (6 mixed studies, LGO, I²={..}%)
- F2 | Incremental AUROC: Combined_Stack_CLR_Meta - Gauge_Metadata (95% CI)  ->  Change in AUROC: learned stacking − recipe-only model (95% CI)
- F2 | A. Primary 6-Test Family, Per-Study LGO & Random-Effects Meta  ->  A. Six confirmatory tests, per-study LGO and random-effects meta-analysis
- F2 | Leave-Lab-Group-Out Bio_CLR_LogReg AUROC  ->  LGO AUROC of CLR logistic regression
- F2 | Count (200 Within-Study Permutations)  ->  Count (200 within-study permutations)
- F2 | B. 200-Permutation Null: True ~0.50 vs. Inflated Pooled  ->  B. 200-permutation null: true ~0.50 vs. inflated pooled
- F2 | Figure 2. Confirmatory Within-Study Contrast Effects & Why Pooled Cross-Study AUROC Inflates  ->  Figure 2. Confirmatory within-study contrasts, and why pooled cross-study AUROC is inflated / (LGO = leave-one-laboratory-group-out)

## F3
- F3 | Within-Study / Bio Only  ->  Within-study / microbiome only
- F3 | Within-Study / Combined  ->  Within-study / plus recipe model
- F3 | Pooled LGO / Bio Only  ->  Pooled LGO / microbiome only
- F3 | Pooled LGO / Combined  ->  Pooled LGO / plus recipe model
- F3 | Classical CLR-LogReg / Stack  ->  CLR logistic regression / learned stacking
- F3 | Dairy-Pretrained GroupDRO SetTrans  ->  Set Transformer (dairy-pretrained, group-robust)
- F3 | A. Win-or-Concede: Classical vs. Dairy-Pre DL  ->  A. Superiority rule: CLR regression vs. Set Transformer
- F3 | Bio CLR / (Pooled)  ->  CLR / (pooled)
- F3 | No-Starter CLR / (Pooled)  ->  Starter-masked / (pooled)
- F3 | Test-Centered CLR / (Pooled)  ->  Study-centered / (pooled)
- F3 | Bio CLR / (Within-Study)  ->  CLR / (within-study)
- F3 | No-Starter CLR / (Within-Study)  ->  Starter-masked / (within-study)
- F3 | Test-Centered CLR / (Within-Study)  ->  Study-centered / (within-study)
- F3 | B. Starter-Masking & Test-Centering Controls  ->  B. Starter-masking and study-centering controls
- F3 | Scratch  ->  No pretraining
- F3 | DairyPre ERM  ->  Dairy-pretrained, standard
- F3 | DairyPre GroupDRO  ->  Dairy-pretrained, group-robust
- F3 | LGO / Within-Study  ->  LGO / within-study
- F3 | LGO / Pooled  ->  LGO / pooled
- F3 | DeFilippisF / 5-Fold  ->  De Filippis dataset / (5-fold CV)
- F3 | C. DL Ablations (Study Probe Acc/F1: ERM={..}/{..}, DRO={..}/{..})  ->  C. Set Transformer ablations (study-identity probe accuracy/F1: / standard={..}/{..}, group-robust={..}/{..})
- F3 | Figure 3. Deep Learning Win-or-Concede Outcome, Starter Controls & Domain Invariance Diagnostics  ->  Figure 3. Deep-network superiority test, starter controls and study-invariance diagnostics / (LGO = leave-one-laboratory-group-out)

## F4
- F4 | Exchangeable / (In-UNINA)  ->  Exchangeable / (within / Naples)
- F4 | Lab Shift / (UNINA -> / NonUNINA)  ->  Lab shift / (Naples → / others)
- F4 | Lab Shift / (NonUNINA / -> UNINA)  ->  Lab shift / (others → / Naples)
- F4 | Tech Shift / (Uncooked)  ->  Curd shift / (uncooked)
- F4 | Tech Shift / (Cooked)  ->  Curd shift / (cooked / curd)
- F4 | Tech Shift / (Pasta filata)  ->  Curd shift / (pasta / filata)
- F4 | Overall Coverage  ->  Overall coverage
- F4 | Raw-Class Coverage  ->  Raw-milk coverage
- F4 | Past-Class Coverage  ->  Pasteurized coverage
- F4 | Nominal 1-alpha = 0.90  ->  Nominal 1 − α = 0.90
- F4 | Empirical Coverage (Fixed Model)  ->  Empirical coverage (fixed model)
- F4 | A. Coverage Breaks Under Lab & Curd Shift (Bio_CLR)  ->  A. Coverage under lab and curd shift (CLR model)
- F4 | Legend (panel B): Bio_CLR_LogReg -> CLR logistic regression; Combined_Stack_CLR_Meta -> Learned stacking
- F4 | In-UNINA (CLR)  ->  Within Naples (CLR)
- F4 | UNINA->Non (CLR)  ->  Naples→others (CLR)
- F4 | UNINA->Non (Comb)  ->  Naples→others (stacking)
- F4 | Non->UNINA (Comb)  ->  Others→Naples (stacking)
- F4 | Abstention Rate {Raw, Past} (%)  ->  No-call rate (%)
- F4 | Singleton Accuracy (%)  ->  Accuracy of single-label calls (%)
- F4 | B. Operating Tradeoff: Abstention vs. Precision  ->  B. Operating trade-off: no-call rate vs. call accuracy
- F4 | Unseen Study / (DecadtH_2024, n=19)  ->  Unseen external / PDO study (n=19)
- F4 | LeaveLabOut PDO / Raw-declared  ->  Leave-lab-out PDO / raw-declared
- F4 | LeaveLabOut PDO / Past-declared  ->  Leave-lab-out PDO / pasteurized-declared
- F4 | Legend (panel C): CERTIFY_RAW -> Raw-milk call; ABSTAIN -> No call; CERTIFY_PAST -> Pasteurized-milk call; EMPTY_OOD -> Empty prediction set
- F4 | Share of Samples (%)  ->  Share of samples (%)
- F4 | C. Facoltative PDO Conformal Decisions (alpha=0.10)  ->  C. PDO cheeses with optional heat treatment: / conformal calls (α = 0.10)
- F4 | Figure 4. Fixed-Model Finite-Sample Mondrian Conformal Coverage Under Shift & Facoltative PDO Audit  ->  Figure 4. Class-conditional (Mondrian) conformal coverage under shift, and calls on PDO cheeses with optional heat treatment

## F5
- F5 | n={..} (kit-risk={..})  ->  n={..} / ({..} flagged)
- F5 | Guild names (panel A): Psychrotrophs_Enterobacterales -> Psychrotrophs and Enterobacterales; Rind_Smear_Halotolerant -> Rind/smear halotolerant taxa; NSLAB -> Non-starter lactic acid bacteria; Other -> Other (ungrouped); Starters and Staphylococci unchanged
- F5 | Sum of Exact Linear Log-Odds SHAP  ->  Sum of exact linear SHAP values (log-odds)
- F5 | A. Dairy Ecological Guild Attributions  ->  A. Summed SHAP value by dairy guild / (flagged = possible reagent contaminant)
- F5 | [KIT RISK]  ->  (defect-study cohort)
- F5 | [STARTER]  ->  (starter species)
- F5 | {..}/6 mix  ->  {..}/6 mixed
- F5 | {..}-Fold LGO Mean CLR Coef (+ Raw / - Past)  ->  Mean CLR coefficient over {..} LGO folds (+ raw milk / − pasteurized milk)
- F5 | B. Top Biomarker SGBs (Purple = Defect/Kit-Risk Context)  ->  B. Top 16 SGBs (purple = defect-study cohort)
- F5 | Raw Products (n=  ->  Raw-milk products (n=
- F5 | Past Products (n=  ->  Pasteurized-milk products (n=
- F5 | Product-Level Prevalence (%)  ->  Product-level prevalence (%)
- F5 | C. Co-Occurrence Null (Within Raw Mixed Products) / E.coli OR=  ->  C. Co-occurrence null (within raw mixed products) / E. coli OR=
- F5 | | S.aureus OR=  ->  | S. aureus OR=
- F5 | Figure 5. Dairy Microbial Guilds, Within-Mixed-Study Consistency, Kit-Risk Flags & Ecological Null  ->  Figure 5. Dairy microbial guilds, within-mixed-study consistency, possible-contaminant flags and ecological null

## Code edits that keep behaviour (not labels)
- F2 | colour/marker/p-text tests on the row label: 'RE Meta' -> 'Random-effects', 'Pooled' -> 'pooled' (the same rows match as before)
- all | output folders figures_v3 -> figures_v5, tables_v3 -> tables_v5 (argparse defaults)
- all | added lookup dicts MODEL_PLAIN, DECISION_PLAIN, GUILD_PLAIN, STUDY_PLAIN and plain_study(), used only for label text
- all | docstring note

## Not changed
- Study codes without a plain name in the glossary stay as in v3: UNINA_SM_2025, CM_UNINA_FFOOD, MASTER_WP4_UNINA_1/2, MASTER_WP4_TEAGASC_1, WolfeBE_2014, WalshAM_2020, QuigleyL_2016 and the other cFMD codes (F1A, F2A). Underscores remain in these codes only.
- 'NWC' (F1B) stays as an abbreviation, as the glossary says.
- Table files (tables_v5/T1-T4) hold the same data as tables_v3; column names and model keys inside them were not renamed.
- F5A shows 'n=8' for the Starters guild. This is the guild SGB count from the data (manuscript Results also says 8). Starter masking removed 5 SGBs; no figure label says 8 for masking.
- F4A legend still sits over the right-hand bars, as in v3 (legend position is plotting logic).
