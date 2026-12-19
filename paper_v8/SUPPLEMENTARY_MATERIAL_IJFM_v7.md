# Supplementary Material

**Article:** Raw-milk cheese authentication from shotgun metagenomes: a cross-laboratory benchmark against declared cheese-making data  
**Authors:** Amin Gouda Mohamed Ibrahim, Mohamed Amin Gouda

---

## Supplementary Methods

### 1. Validation Tiers, Non-Sequencing Benchmarks, and Modeling Arms (Supplementary Table S1)

| Component | Arm or tier | Specification | Estimand and scope |
|---|---|---|---|
| **Validation tiers** | Tier 1A: within-study cross-validation (up to 5 folds, capped by minority-class keys: 5 in the three confirmatory studies and `GardonH_2025`, 4 in `FalardeauJ_2023`, 3 in `CM_UNINA_FFOOD`, and 2 in `MASTER_WP4_UNINA_1` and `WalshAM_2020`; product-key grouped) | `UNINA_SM_2025`, `DeFilippisF_xxxx`, `WolfeBE_2014` (confirmatory); `GardonH_2025`, `CM_UNINA_FFOOD`, `FalardeauJ_2023`, `MASTER_WP4_UNINA_1`, `WalshAM_2020`, and pooled 10-study CV (exploratory; `SantAnnaMF_2025` and `SaakC_2023` excluded with 1 minority key) | Within-study AUROC; stratified 10-study AUROC |
| | Tier 1B: UNINA ↔ other laboratories | Two-way hold-out between UNINA (*n* = 381, including `MASTER_WP4_TEAGASC_1`) and non-UNINA laboratories (*n* = 515, including 315 profiles from 5 mixed labs; confirmatory within mixed studies) | Pair-weighted within-study AUROC; ΔAUROC vs. recipe-only model |
| | Tier 2A: restricted subsets | Selected-starter uncooked/semi-cooked subset (*n* = 168, 97 keys); complete-metadata subset (*n* = 445, 199 keys; profiles with curd technology and starter both reported, so mixed studies `GardonH_2025`, `SantAnnaMF_2025` and `SaakC_2023` drop out; exploratory) | Within-study AUROC under 5-fold CV and LGO over the laboratory groups present (4 and 8, respectively) |
| | Tier 2B: LGO (12 groups), LOSO (22 studies), sensitivity | 12-group LGO (confirmatory); 22-study LOSO; LGO without optional thermization (*n* = 819, 529 keys); per-lab LGO across 6 mixed labs; 200 permutations | Within-study AUROC across 10 mixed studies vs. pooled AUROC |
| | Tier 3: curd technology and core/rind | LGO predictions stratified by curd technology; core ↔ rind transfer (*n* = 623 core, 212 rind; exploratory) | Technology-stratified and core/rind-transfer AUROC |
| **Non-sequencing benchmarks** | Recipe-only model (primary baseline) | *L*<sub>2</sub> logistic regression (`class_weight="balanced"`) on one-hot curd technology, starter type, milk species, cheese part, and 2 missingness flags | Predictability from declared recipe |
| | Sequencing-protocol model | *L*<sub>2</sub> logistic regression on DNA extraction kit, sequencing platform, standardized `log(1 + reads)`, median read length, and 2 missingness flags | Technical protocol confounding |
| **Microbiome models and controls** | CLR and presence/absence logistic regression | Nested-*C* *L*<sub>2</sub> logistic regression on SGBs in ≥ 2 training samples; CLR (*ε* = 10<sup>−4</sup> on 0–100% abundances) or binary detection | Linear compositional vs. presence/absence signal |
| | Tree ensembles (exploratory) | Random forest, histogram gradient boosting, XGBoost, LightGBM on CLR + presence/absence of SGBs in ≥ 5 training samples | Nonlinear taxon interactions |
| | Starter-masked and study-centered controls | (i) Zeroing 5 starter SGBs prior to CLR or binary presence/absence; (ii) label-free per-study CLR centering relative to the global training mean, applied to training studies and to each held-out study with *n* ≥ 5 (needs a batch of test profiles) | Sensitivity to starter species and study shift |
| **Fusion models** | Learned stacking (primary) | Balanced logistic meta-learner (*C* = 1.0) on up to 5-fold inner logits of probabilities clipped to `[10^-4, 1 - 10^-4]` of recipe-only and CLR models | Six confirmatory Holm contrasts |
| | Equal-weight, mixed-only stacking, presence/absence stacking, and feature concatenation | Fixed 0.5/0.5 logit average; stacker fitted on mixed studies only; stacker on recipe and presence/absence logits (Table S5); unified regularized model on CLR + 2× recipe features; no stacker could be fitted where inner splits lacked both classes (Tier 1A `MASTER_WP4_UNINA_1`, `WalshAM_2020`) | Robustness against single-class stacker distortion |

### 2. Cohort, Split, and Tuning Details

- **MetaRefSGB builds:** Profiles span Mar22 (12 studies, 303 profiles), Jan25 (6 studies, 329 profiles), and unlisted builds for `GardonH_2025`, `UNINA_SM_2025`, `SantAnnaMF_2025`, and `YasirM_2023` (264 profiles).
- **GardonH_2025 curd mapping:** Following Irlinger et al. (2024), *pâte pressée cuite* mapped to cooked curd, and pressed uncooked, blue, soft, and lactic curds to uncooked curd.
- **Laboratory groups (primary):** Each study forms its own group except: UNINA = `CM_UNINA_FFOOD`, `UNINA_SM_2025`, `MASTER_WP4_UNINA_1`, `MASTER_WP4_UNINA_2`, `DeFilippisF_xxxx` and `MASTER_WP4_TEAGASC_1` (the latter extracted at Teagasc but processed with the MASTER extraction kit and sequencing platform of the UNINA MASTER datasets); Teagasc = `WalshAM_2020`, `BertuzziAS_2018`, `QuigleyL_2016`, `LeechJ_2020` (one research group; ENA submitter Teagasc); Parma = `MilaniC_2019`, `FontanaF_2023` (University of Parma); Dutton = `WolfeBE_2014`, `SaakC_2023` (one principal investigator). No duplicate samples crossed groups (checked by run, BioSample, MD5 and profile similarity). Supplementary Table S7 reports the alternative groupings.
- **Source-record corrections:** (i) Rind and core of one cheese under one product key: `UNINA_SM_2025` pecorino wheels C (SRR34821028/29) and D (SRR34821020/23), previously keyed by compartment; `WalshAM_2020` pairs CS_32, CS_41, CS_47 and CS_42 with CS_R42 ("Mild"); `LeechJ_2020` wagashi FS00a/b. (ii) `SantAnnaMF_2025` SRR30729963 keyed to cheese W (library WCS2). (iii) Milk species from product names: `CM_UNINA_FFOOD` FFOOD_248 and FFOOD_281 (buffalo mozzarella) to water buffalo, FFOOD_321, 323, 328 and 407 (pecorino) to sheep; probe FFOOD_224 to water buffalo and FFOOD_226 to sheep; `WolfeBE_2014` 894_Twig_Tomme to goat. (iv) Six `BertuzziAS_2018` profiles (ERS2032125–ERS2032130; ENA titles D1–D3, S1–S3) are commercial smear-culture mixes and were excluded. The override and exclusion files are archived with the scripts.
- **Unnamed product keys:** The 192 records that fell back to sample ID comprise 190 in single-class studies (including 4 in `YangC_2021`) and 2 in `WalshAM_2020`.
- **Tier sample counts:** The non-UNINA laboratories in Tier 1B (*n* = 515) include 315 samples across 5 mixed labs. Core-versus-rind transfer (*n* = 623 core vs. 212 rind) excludes 61 samples labeled neither or both.
- **Within-study pairs per mixed laboratory (6,811 total):** UNINA 3,271; `GardonH_2025` 1,856; Teagasc (`WalshAM_2020`) 684; `FalardeauJ_2023` 640; `SantAnnaMF_2025` 192; Dutton 168 (`WolfeBE_2014` 96, `SaakC_2023` 72).
- **Product keys shared across row-based splits:** In conformal technology hold-outs, 6 product keys (4 single-label and 2 dual-label) spanned technologies across train and test. Core-versus-rind transfer shared 13 product keys (6 in `GardonH_2025`, 3 in `SantAnnaMF_2025`, 2 in `UNINA_SM_2025`, 1 in `LeechJ_2020`, and 1 in `MASTER_WP4_TEAGASC_1`).
- **Inner tuning of *C*:** Held-out laboratory, study and technology splits grouped inner folds by laboratory group (≥ 4 groups), falling back to study (≥ 3) and then product key; k-fold CV and the within-UNINA conformal splits grouped them by product key. *C* was selected by pooled inner AUROC over up to 3 stratified group folds. When fewer than two folds were possible or no inner split held both classes, *C* defaulted to 0.05 (> 100 features) or 1.0; with one usable split, *C* was chosen on that split alone and stayed at the first grid value (0.01) if its pooled validation labels held one class. Tuning reused the outer-fold preprocessing; the stacker refitted transforms inside its inner folds but reused the outer *C*.
- **Starter-masked control:** The five masked starter SGBs were *Streptococcus thermophilus*, *Lactococcus lactis*, *Lactococcus cremoris*, *Lactobacillus helveticus*, and *Lactobacillus delbrueckii*.
- **Conformal splits inside UNINA:** 56/22/22 nominal and 55/22/23 realized, with 8 pasteurized calibration products (8–15 samples) per split; `MASTER_WP4_TEAGASC_1` (one product key) always fell in training. The pasteurized threshold was infinite in 2 of 5 splits at $\alpha = 0.10$ (the splits with 8 calibration samples) and in all 5 splits at $\alpha = 0.05$; Table 3 reports mean coverage across the five splits.
- **Conformal quantile rule:** NumPy's "higher" quantile rule returns the $(k + 1)$-th order statistic whenever $k = \lceil (n_y + 1)(1 - \alpha) \rceil < n_y$, one calibration rank more conservative than the exact finite-sample quantile.

### 3. Reagent-Contaminant Flag

- **Flagged genera:** An SGB was flagged as a possible reagent contaminant when it belonged to 1 of 11 genera from Table 1 of Salter et al. (2014) that are not typical cheese taxa: *Acinetobacter*, *Bradyrhizobium*, *Brevundimonas*, *Burkholderia*, *Comamonas*, *Cutibacterium* (*Propionibacterium* in Salter et al.), *Methylobacterium*, *Novosphingobium*, *Ralstonia*, *Sphingomonas*, and *Stenotrophomonas*. Dairy-associated genera on the same list (for example *Pseudomonas*, *Psychrobacter*, *Corynebacterium*, *Brevibacterium*, *Brochothrix*, and *Streptococcus*) were not flagged. *Thermus*, which is not on that list, was treated as a cheese taxon (Quigley et al., 2016).

---

## Supplementary Figure S1. Cohort curation flow

<div class="fig-box">
<img src="figures/FS1_cohort_flowchart.png" alt="Supplementary Figure S1" />
<div class="fig-caption"><strong>Supplementary Fig. S1.</strong> Curation of the strict binary cohort (790 cFMD binary records plus 164 recovered profiles = 954 candidates; 58 excluded, including 6 commercial culture mixes; source-record corrections; <em>N</em> = 896) and of the external optional-heat-treatment probe (mostly PDO cheeses; 201 records, 1 excluded, <em>n</em> = 200). The flowchart quotes the cFMD label "Facoltative" (optional heat treatment).</div>
</div>

## Supplementary Table S2. Prior Evidence Summary

| Analytical domain | Representative studies | Main matrix and validation design | Key finding relative to the present study |
|---|---|---|---|
| **Biochemical heat-treatment markers** | Pellegrino et al. (1997); Chávarri et al. (1998); EFSA et al. (2021); Todaro et al. (2021); Licitra et al. (2023); Sibono et al. (2024); Alewijn et al. (2018); Barbu et al. (2021) | ALP surveys, lactoperoxidase, volatile & metabolomic fingerprinting mostly within one cheese type | Heat gradients in large/cooked wheels and ovine/mold phosphatases break ALP limits; non-ALP markers lack cross-variety external confirmation |
| **Within-type vs. multi-type cheese microbiology** | Van Hoorde et al. (2010); Quigley et al. (2012); Delcenserie et al. (2014); Wolfe et al. (2014); Salazar et al. (2018); Reuben et al. (2023); Tzora et al. (2026) | Paired cheese comparisons vs. 137-type rind survey and 824/322-sample multi-study 16S meta-analyses | Within-type diversity differences often co-vary with producer; in pooled amplicons, experimental variables explain `55.6%` of genus variance and pasteurization explains `1.8%` in a separate ripening model |
| **Ecological origins & PDO debate** | Somers et al. (2001); Didienne et al. (2012); Bokulich and Mills (2013); Montel et al. (2014); Gatti et al. (2014); O'Sullivan et al. (2015); Quigley et al. (2016); Frétin et al. (2018); Kable et al. (2019); Fontana et al. (2023); Cocconcelli et al. (2023); Irlinger et al. (2024); Neviani et al. (2024); Alexa et al. (2024); Gardon et al. (2025); de Sant'Anna et al. (2025); Giagnoni et al. (2026) | Milk-to-cheese tracking, vat/plant biofilms, viable vs. total DNA, PDO microbial succession | NWC starters, plant house flora, heat-resistant NSLAB, and dead DNA reduce milk-origin signal in ripened cheese |
| **Curated resources & food ML** | Walsh et al. (2018, 2020); Markusková et al. (2021); Blanco-Míguez et al. (2023); Carlino et al. (2024); Magarelli et al. (2024); Valentino et al. (2025); Sabater et al. (2026); Liu et al. (2026); Sadurski et al. (2026); Dobrovolny et al. (2022) | cFMD (`2,533` food metagenomes; `0.97` food-category AUROC); single-study PDO classifiers (`0.92–0.93` AUROC); 15-laboratory ring trial of a species-identification metabarcoding assay | Strong internal classification when test cheeses come from training producers/studies; sequencing-based food tests can pass ring trials (Dobrovolny et al.), but, to our knowledge, no cross-laboratory recipe-benchmarked classifier for milk heat treatment has been tested this way |
| **Cross-study microbiome transfer & abstention** | Nygaard et al. (2016); Breiman (1996); Thomas et al. (2019); Wirbel et al. (2019, 2021); Topçuoğlu et al. (2020); Volkmann et al. (2019); Vovk (2013); Vovk et al. (2022); Barber et al. (2023); Dudek et al. (2024); Foxx and Rivers (2025); Romano et al. (2025); Zhang et al. (2026); Chen and Tyler (2020); Austin et al. (2025); Pope et al. (2025) | Cross-cohort clinical disease benchmarks (`CRC`, `Parkinson's`), city-origin metagenomes, omics vs. clinical baselines, conformal prediction | Cross-study generalization drops sharply, and leave-one-city-out origin error far exceeds 10-fold CV (Chen and Tyler); batch correction can mislead unbalanced cohorts, though DEBIAS-M improved cross-study prediction (Austin et al.); L2 logistic regression matched random forest in one cohort (median AUROC `0.680` vs. `0.695`; Topçuoğlu et al.); neural domain-robust methods did not consistently beat LightGBM across studies (Zhang et al.), but a pretrained microbiome language model beat baselines on independent studies (Pope et al.); shift breaks marginal coverage |

---

## Supplementary Table S3. Recipe-Matched Conditional Permutation Results (*N* = 896; Sensitivity Analysis)

All readouts used the identical fixed-*C* (*C* = 0.05) 12-group LGO CLR logistic regression pipeline from `run_phase1_v5.py`, shuffling product-label units 1,000 times strictly within `study × curd technology × starter culture` cells (`run_side_a_v5.py`). Cells do not match milk species or cheese part, and an unreported technology or starter is its own code.

### S3A. Conditional Permutation Null vs. Observed AUROC (1,000 replicates)

| Readout | Observed AUROC | Recipe-matched null (mean ± SD) | *p*-value (`(k+1)/1001`) |
|---|---:|---:|---:|
| Within-study AUROC (6,811 pairs, 10 studies) | **0.7407** | 0.5933 ± 0.0388 | **0.0010** (0/1,000 ≥ obs) |
| Inside matched cells (14 cells, 2,901 pairs) | **0.7180** | 0.4989 ± 0.0632 | **0.0010** (0/1,000 ≥ obs) |
| Inside complete-metadata matched cells (8 cells, 929 pairs) | 0.6179 | 0.4969 ± 0.1119 | 0.1419 (141/1,000 ≥ obs) |
| Pooled AUROC | **0.7943** | 0.6717 ± 0.0383 | **0.0010** (0/1,000 ≥ obs) |

### S3B. Matched Cells Holding Both Milk Classes (14 cells, 2,901 sample pairs, 1,867 product pairs, 215 product units)

| Cell (`study × technology × starter`) | Complete metadata | Raw samples (units) | Past. samples (units) | Pairs | CLR AUROC |
|---|---|---:|---:|---:|---:|
| `GardonH_2025 × Uncooked × Unreported` | No | 104 (98) | 16 (16) | 1,664 | 0.785 |
| `FalardeauJ_2023 × Uncooked × Selected` | Yes | 16 (4) | 40 (11) | 640 | 0.634 |
| `SantAnnaMF_2025 × Unreported × Unreported` | No | 24 (2) | 8 (1) | 192 | 0.740 |
| `UNINA_SM_2025 × Semicooked × Selected` | Yes | 8 (8) | 17 (14) | 136 | 0.426 |
| `UNINA_SM_2025 × Uncooked × Selected` | Yes | 21 (21) | 5 (5) | 105 | 0.724 |
| `SaakC_2023 × Unreported × Unreported` | No | 6 (1) | 12 (2) | 72 | 0.347 |
| `WalshAM_2020 × Semicooked × Unreported` | No | 13 (1) | 3 (1) | 39 | 0.769 |
| `DeFilippisF_xxxx × Uncooked × Selected` | Yes | 2 (2) | 9 (3) | 18 | 0.444 |
| `DeFilippisF_xxxx × Semicooked × Selected` | Yes | 3 (3) | 3 (2) | 9 | 1.000 |
| `WolfeBE_2014 × Semicooked × Selected` | Yes | 3 (3) | 3 (3) | 9 | 1.000 |
| `CM_UNINA_FFOOD × Uncooked × Selected` | Yes | 2 (2) | 3 (3) | 6 | 0.333 |
| `WalshAM_2020 × Uncooked × Selected` | Yes | 6 (1) | 1 (1) | 6 | 1.000 |
| `WolfeBE_2014 × Unreported × Selected` | No | 1 (1) | 3 (3) | 3 | 1.000 |
| `UNINA_SM_2025 × Semicooked × Unreported` | No | 2 (2) | 1 (1) | 2 | 1.000 |

### S3C. Biomarker Prevalence Direction Inside the 14 Matched Cells (215 product units; any detection per unit, weighted by raw × pasteurized product pairs)

| Taxon | Product-pair-weighted diff. (raw − past.) | Cells (raw > past. / past. > raw) | Units present | Matches current mixed-study direction |
|---|---:|---|---:|---|
| *Enterococcus faecalis* | +0.593 | 8 / 0 | 100 | Yes |
| *Lacticaseibacillus paracasei* | +0.404 | 7 / 2 | 135 | Yes |
| *Lacticaseibacillus rhamnosus* | +0.231 | 4 / 1 | 41 | Yes |
| *Brevibacterium aurantiacum* | +0.105 | 10 / 2 | 172 | Yes |
| *Schleiferilactobacillus harbinensis* | +0.077 | 6 / 1 | 25 | Yes |
| *Leuconostoc mesenteroides* | +0.050 | 8 / 4 | 152 | Yes |
| *Limosilactobacillus fermentum* | +0.026 | 3 / 0 | 6 | Yes |
| *Lacticaseibacillus casei* | +0.011 | 3 / 1 | 4 | Yes |
| *Lactococcus lactis* | +0.006 | 4 / 2 | 205 | Yes |
| *Thermus thermophilus* | 0.000 | 1 / 2 | 3 | No net difference in cells (mixed −0.090) |
| *Lactobacillus delbrueckii* | −0.041 | 3 / 5 | 65 | No (mixed +0.026) |
| *Streptococcus raffinosi* | 0.000 | 0 / 0 | 0 | Absent (mixed −0.023) |

*Notes:* The last column compares with the mean per-study product prevalence difference across the 10 current mixed studies: 9 of 12 taxa match, 1 reverses, 1 (*T. thermophilus*) shows zero net weighted difference, and 1 (*S. raffinosi*) is absent from all 14 cells.

---

## Supplementary Table S4. Top 12 species-level genome bins (SGBs) ranked by exact linear SHAP attribution across 896 cheeses, with 10-mixed-study consistency

| Species (MetaPhlAn 4 SGB) | Guild | Mean LGO *β* ± SD | SHAP | Raw prev. (%) | Past. prev. (%) | Mixed direction (raw>past / past>raw) | Note |
|---|---|---:|---:|---:|---:|---|---|
| *Lactobacillus delbrueckii* | Starters | +0.274 ± 0.081 | 0.449 | 47.3 | 44.7 | 5/10 / 5/10 | Masked starter |
| *Lacticaseibacillus paracasei* | NSLAB | +0.188 ± 0.032 | 0.334 | 75.6 | 62.2 | 5/10 / 2/10 | Top NSLAB SHAP |
| *Leuconostoc mesenteroides* | Starters | +0.161 ± 0.019 | 0.324 | 59.1 | 43.2 | 6/10 / 3/10 | Adjunct / vat taxon |
| *Enterococcus faecalis* | NSLAB | +0.126 ± 0.030 | 0.227 | 35.5 | 12.1 | **8/10 / 0/10** | Strongest in-cell shift (+0.593) |
| *Lactococcus cremoris* | Starters | −0.139 ± 0.039 | 0.224 | 82.9 | 66.0 | 4/10 / 3/10 | Masked starter |
| *Limosilactobacillus fermentum* | NSLAB | +0.136 ± 0.014 | 0.221 | 20.9 | 1.5 | **5/10 / 0/10** | Exploratory NSLAB |
| *Brevibacterium aurantiacum* | Rind/smear | −0.087 ± 0.008 | 0.206 | 83.5 | 65.4 | 7/10 / 2/10 | Smear taxon |
| *Lactococcus laudensis* | Ungrouped | −0.129 ± 0.044 | 0.195 | 33.4 | 32.9 | 2/10 / 6/10 | Psychrotrophic LAB |
| *Corynebacterium casei* | Rind/smear | +0.096 ± 0.049 | 0.195 | 54.9 | 32.3 | 6/10 / 2/10 | Smear taxon |
| *Streptococcus raffinosi* | Ungrouped | −0.104 ± 0.010 | 0.185 | 2.7 | 5.0 | 0/10 / 1/10 | Rare; described from human milk (Nguyen et al., 2024); 9 profiles from one study |
| *Thermus thermophilus* | Ungrouped | −0.198 ± 0.071 | 0.182 | 3.0 | 12.0 | 2/10 / 2/10 | 48 past. vs. 19 raw detections; 42 of the 48 from the Teagasc group (32 at ≤ 0.3% in `BertuzziAS_2018`; 10 from the pink-discoloration study, Quigley et al., 2016); 17 of the 19 raw from UNINA |
| *Psychrobacter immobilis* | Psychrotrophs | −0.164 ± 0.034 | 0.167 | 41.7 | 46.6 | 5/10 / 4/10 | Psychrotroph |

---

## Supplementary Table S5. Exploratory ΔAUROC Contrasts Not in the Holm Family (*N* = 896)

| Contrast (*n* \| product keys) | Scope | Baseline (recipe) | Comparator | ΔAUROC [95% CI] | *p*<sub>boot</sub> |
|---|---|---:|---:|---|---:|
| 5-fold CV, GardonH_2025 (132 \| 126)* | Single study | 0.6646 | Learned stack 0.9052 | +0.2406 [+0.1076, +0.3733] | 0.0010 |
| 4-fold CV, FalardeauJ_2023 (56 \| 15) | Single study | 0.5000 | Learned stack 0.2328 | −0.2672 [−0.4531, −0.0265] | 0.0346 |
| Selected non-cooked LGO (168 \| 97) | Within-study | 0.4979 | Equal-weight 0.7430 | +0.2450 [+0.0965, +0.3451] | 0.0030 |
| Complete metadata LGO (445 \| 199) | Within-study | 0.6668 | Learned stack 0.7948 | +0.1280 [+0.0550, +0.1894] | 0.0014 |
| 12-lab LGO (896 \| 541) | Within-study | 0.7569 | Mixed-only stack 0.8460 | +0.0891 [+0.0204, +0.1591] | 0.0120 |
| 22-study LOSO (896 \| 541) | Within-study | 0.7536 | Learned stack 0.8229 | +0.0693 [−0.0010, +0.1390] | 0.0546 |
| No opt. thermization LGO (819 \| 529) | Within-study | 0.7464 | Learned stack 0.8438 | +0.0974 [+0.0241, +0.1722] | 0.0084 |
| 5-fold CV, UNINA_SM_2025 (99 \| 78) | Single study | 0.8978 | P/A stack 0.9395 | +0.0416 [+0.0028, +0.0923] | 0.0340 |
| 5-fold CV, DeFilippisF_xxxx (51 \| 34) | Single study | 0.9438 | P/A stack 0.9343 | −0.0095 [−0.0810, +0.0619] | 0.7486 |
| 5-fold CV, WolfeBE_2014 (22 \| 21) | Single study | 0.8958 | P/A stack 0.9271 | +0.0312 [−0.0714, +0.1429] | 0.5663 |
| 12-lab LGO (896 \| 541) | Within-study | 0.7569 | P/A stack 0.8433 | +0.0865 [+0.0150, +0.1526] | 0.0110 |
| UNINA → other labs (315 \| 178)* | Within-study | 0.6106 | P/A stack 0.8110 | +0.2004 [+0.1006, +0.2951] | 0.0010 |
| Other labs → UNINA (325 \| 163) | Within-study | 0.8234 | P/A stack 0.8637 | +0.0402 [−0.0509, +0.1387] | 0.4888 |
| 22-study LOSO (896 \| 541) | Within-study | 0.7536 | P/A stack 0.8213 | +0.0677 [−0.0027, +0.1266] | 0.0590 |

*Notes:* P/A stack = learned stacking of recipe and binary presence/absence logits (diagnostic combiner; main text Section 2.3). Asterisks (\*) mark a study with unreported starter culture (GardonH_2025) and a transfer contrast whose targets include such studies (GardonH_2025, SantAnnaMF_2025, SaakC_2023); missing starter data push the recipe-only baseline toward 0.50. Complete metadata LGO keeps profiles with curd technology and starter both reported, so these three mixed studies drop out. These contrasts are exploratory and carry no Holm adjustment; the confirmatory family (*m* = 6) is in main-text Table 2. On selected non-cooked LGO, learned stacking scored 0.6808.

---

## Supplementary Table S6. Class-Conditional Conformal Operating Characteristics for UNINA → All Other-Lab Targets ($\alpha = 0.10$, *N* = 896)

| Split (*n* cal raw/past.; *n* test) | Model | Overall cov. | Raw cov. | Past. cov. | Mean set size | No call (%) | Empty (%) | Single-call acc. (%) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Lab shift: UNINA → others, all (116.8/22.2; 515) | CLR logistic reg. | 0.746 | 0.626 | 0.976 | 1.40 | 40.3 | 0.0 | 56.0 |
| Lab shift: UNINA → others, all (116.8/22.2; 515) | Learned stacking | 0.739 | 0.610 | 0.988 | 1.33 | 33.2 | 0.0 | 60.6 |

*Notes:* Rows use all non-UNINA test profiles (*n* = 515); main-text Table 3 gives the mixed-study subset (*n* = 315). Fig. 4B labels the learned-stacking point of this split.

---

## Supplementary Table S7. Primary analysis and sensitivity to laboratory grouping and source records

All columns except *Published* (the earlier Google Colab run) were rebuilt from the cFMD v1.3.2 Zenodo archive with the archived scripts (Python 3.13.18; scikit-learn 1.10.0, XGBoost 3.4.1, LightGBM 4.7.0, SHAP 0.54.1). **Primary:** corrected source records (*N* = 896; Supplementary Methods §2) and provenance-based grouping (12 groups): `MASTER_WP4_TEAGASC_1` with UNINA, and the Teagasc (4 studies), Parma (2) and Dutton (2) studies merged. **TEAGASC_1 with Teagasc:** as primary, but `MASTER_WP4_TEAGASC_1` grouped with the Teagasc studies (12 groups). **UNINA + Teagasc block:** UNINA and all Teagasc datasets in one group (11 groups; `WalshAM_2020` then sits on the UNINA side of Tier 1B). **18 groups, corrected:** the earlier grouping, in which each non-UNINA study forms its own group, with corrected records. **18 groups, as published (rebuilt):** the earlier grouping and as-published records (*N* = 902); it differs from *Published* only where tied inner-CV choices of *C* or tree-ensemble implementations changed with library versions. Δ stack = learned stacking − recipe-only AUROC; Holm *p* over the six confirmatory contrasts; RE = random-effects stacking gain across held-out mixed laboratories (HKSJ). Further variants with as-published records are archived with the scripts (`reruns_v7.3`).

| Statistic                            | Primary (main text)    | TEAGASC_1 with Teagasc   | UNINA + Teagasc block   | 18 groups, corrected   | 18 groups, as published (rebuilt)   | Published              |
|:-------------------------------------|:-----------------------|:-------------------------|:------------------------|:-----------------------|:------------------------------------|:-----------------------|
| N (raw / past.)                      | 896 (656/240)          | 896 (656/240)            | 896 (656/240)           | 896 (656/240)          | 902 (656/246)                       | 902 (656/246)          |
| Lab groups (mixed)                   | 12 (6)                 | 12 (6)                   | 11 (5)                  | 18 (7)                 | 18 (7)                              | 18 (7)                 |
| UNINA_SM_2025 CLR                    | 0.780                  | 0.780                    | 0.780                   | 0.780                  | 0.879                               | 0.879                  |
| UNINA_SM_2025: Δ stack (Holm p)      | +0.033 (0.296)         | +0.033 (0.296)           | +0.033 (0.370)          | +0.033 (0.296)         | +0.057 (0.117)                      | +0.057 (0.117)         |
| DeFilippisF_xxxx: Δ stack (Holm p)   | −0.041 (0.834)         | −0.041 (0.919)           | −0.041 (0.919)          | −0.041 (0.919)         | −0.041 (0.919)                      | −0.041 (0.919)         |
| WolfeBE_2014: Δ stack (Holm p)       | +0.010 (0.896)         | +0.010 (1.000)           | +0.010 (0.937)          | +0.010 (1.000)         | +0.052 (1.000)                      | +0.052 (1.000)         |
| LGO recipe / CLR / stack             | 0.757 / 0.746 / 0.849  | 0.745 / 0.743 / 0.832    | 0.764 / 0.730 / 0.818   | 0.745 / 0.751 / 0.829  | 0.746 / 0.751 / 0.828               | 0.746 / 0.748 / 0.829  |
| LGO: Δ stack (Holm p)                | +0.092 (0.038)         | +0.087 (0.029)           | +0.053 (0.521)          | +0.084 (0.112)         | +0.083 (0.134)                      | +0.083 (0.127)         |
| UNINA → others (Holm p)              | 0.611 → 0.788 (0.017)  | 0.622 → 0.815 (0.004)    | 0.618 → 0.759 (0.121)   | 0.622 → 0.815 (0.004)  | 0.696 → 0.856 (0.001)               | 0.696 → 0.856 (0.001)  |
| Others → UNINA (Holm p)              | 0.823 → 0.876 (0.834)  | 0.821 → 0.842 (1.000)    | 0.855 → 0.823 (0.937)   | 0.821 → 0.840 (1.000)  | 0.823 → 0.841 (1.000)               | 0.823 → 0.841 (1.000)  |
| RE gain, k (HKSJ p; I²)              | +0.119, 6 (0.037; 53%) | +0.103, 6 (0.042; 67%)   | +0.117, 5 (0.087; 80%)  | +0.116, 7 (0.064; 75%) | +0.123, 7 (0.072; 81%)              | +0.124, 7 (0.072; 81%) |
| Recipe-matched: CLR vs null (p)      | 0.741 vs 0.593 (0.001) | 0.739 vs 0.594 (0.001)   | 0.725 vs 0.586 (0.001)  | 0.739 vs 0.593 (0.001) | 0.737 vs 0.592 (0.001)              | 0.737 vs 0.592 (0.001) |
| 14 matched cells (p)                 | 0.718 (0.001)          | 0.720 (0.001)            | 0.721 (0.001)           | 0.720 (0.001)          | 0.716 (0.002)                       | 0.716 (0.002)          |
| 8 complete cells (p)                 | 0.618 (0.142)          | 0.624 (0.132)            | 0.630 (0.128)           | 0.624 (0.131)          | 0.623 (0.142)                       | 0.623 (0.142)          |
| Complete-metadata LGO: CLR vs recipe | 0.764 vs 0.667         | 0.773 vs 0.604           | 0.792 vs 0.688          | 0.773 vs 0.604         | 0.773 vs 0.604                      | 0.773 vs 0.604         |
| Positive recipe weights              | 12/12                  | 12/12                    | 11/11                   | 18/18                  | 18/18                               | 18/18                  |
| Probe raw calls (past.-declared)     | 34/78                  | 35/78                    | 24/78                   | 35/78                  | 34/78                               | 34/78                  |
| *Thermus* LGO coefficient            | −0.198                 | −0.235                   | −0.180                  | −0.299                 | −0.320                              | −0.275                 |

---

## Supplementary Data Files (`tables/`)

- **Supplementary Data T1 (`tables/T1_strict_22study_cohort.csv/.md`):** Complete 22-study metadata summary (`N = 896`, `541` product keys, laboratory groups, project accessions of the cohort samples, curd technologies, starters; the 8 `MASTER_WP4_TEAGASC_1` profiles have ENA sample records under PRJEB70611 but no public reads). Systematic sample-by-sample audit of whether original cFMD heat-treatment declarations derive from vat logs or PDO product rules remains incomplete beyond the four studies verified against NCBI BioSample and source papers (`FalardeauJ_2023`, `SaakC_2023`, `GardonH_2025`, `SantAnnaMF_2025`).
- **Supplementary Data T2 (`tables/T2_benchmark_primary_and_exploratory.csv/.md`):** Classical ΔAUROC contrasts (`198` rows across all validation tiers and fusion combiners: learned stacking, equal-weight fusion, mixed-only stacking, and feature concatenation). In Tier 1A `MASTER_WP4_UNINA_1` and `WalshAM_2020`, no stacker could be fitted; their mixed-only stacking rows repeat the equal-weight fallback and are not independent fits.
- **Supplementary Data T3 (`tables/T3_conformal_operating_characteristics.csv/.md`):** Complete 36-configuration Mondrian conformal summary (`CLR logistic regression` and `learned stacking` across `α = 0.05` and `0.10`).
- **Supplementary Data T4 (`tables/T4_top_sgbs_within_mixed_audit.csv/.md`):** Top 25 SHAP-ranked SGBs plus *Lacticaseibacillus rhamnosus* (rank 28) with 12-fold LGO coefficients, 10-mixed-study product prevalences, and corrected *Thermus thermophilus* cohort annotation (`is_kit_contaminant_risk = False`).

---

## References cited only in the Supplementary Material

All other references are listed in the main manuscript.

- Austin, G.I., Brown Kav, A., ElNaggar, S., Park, H., Biermann, J., Uhlemann, A.-C., et al., 2025. Processing-bias correction with DEBIAS-M improves cross-study generalization of microbiome-based prediction models. *Nat. Microbiol.* 10, 897–911. https://doi.org/10.1038/s41564-025-01954-4
- Chen, J.C., Tyler, A.D., 2020. Systematic evaluation of supervised machine learning for sample origin prediction using metagenomic sequencing data. *Biol. Direct* 15, 29. https://doi.org/10.1186/s13062-020-00287-y
- Nguyen, H.V., Trinh, A.T.V., Bui, L.N.H., Hoang, A.T.L., Tran, Q.T.L., Trinh, T.T., 2024. *Streptococcus raffinosi* sp. nov., isolated from human breast milk samples. *Int. J. Syst. Evol. Microbiol.* 74, 006442. https://doi.org/10.1099/ijsem.0.006442
- Pope, Q., Varma, R., Tataru, C., David, M.M., Fern, X., 2025. Learning a deep language model for microbiomes: The power of large scale unlabeled microbiome data. *PLoS Comput. Biol.* 21, e1011353. https://doi.org/10.1371/journal.pcbi.1011353
