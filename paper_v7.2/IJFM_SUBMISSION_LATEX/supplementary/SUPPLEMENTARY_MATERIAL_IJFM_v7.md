# Supplementary Material

**Article:** Raw-milk cheese authentication from shotgun metagenomes: a cross-laboratory benchmark against declared cheese-making data  
**Authors:** Amin Gouda Mohamed Ibrahim, Mohamed Amin Gouda

---

## Supplementary Methods

### 1. Validation Tiers, Non-Sequencing Benchmarks, and Modeling Arms (Supplementary Table S1)

| Component | Arm or tier | Specification | Estimand and scope |
|---|---|---|---|
| **Validation tiers** | Tier 1A: within-study cross-validation (up to 5 folds, capped by minority-class keys: 5 in the three confirmatory studies and `GardonH_2025`, 4 in `FalardeauJ_2023`, 3 in `CM_UNINA_FFOOD`, and 2 in `MASTER_WP4_UNINA_1` and `WalshAM_2020`; product-key grouped) | `UNINA_SM_2025`, `DeFilippisF_xxxx`, `WolfeBE_2014` (confirmatory); `GardonH_2025`, `CM_UNINA_FFOOD`, `FalardeauJ_2023`, `MASTER_WP4_UNINA_1`, `WalshAM_2020`, and pooled 10-study CV (exploratory; `SantAnnaMF_2025` and `SaakC_2023` excluded with 1 minority key) | Within-study AUROC; stratified 10-study AUROC |
| | Tier 1B: UNINA ↔ other laboratories | Two-way hold-out between UNINA (*n* = 373) and non-UNINA laboratories (*n* = 529, 6 mixed labs; confirmatory within mixed studies) | Pair-weighted within-study AUROC; ΔAUROC vs. recipe-only model |
| | Tier 2A: restricted subsets | Selected-starter uncooked/semi-cooked subset (*n* = 168, 97 keys); complete-metadata subset (*n* = 445, 199 keys, excluding `GardonH_2025`, `SantAnnaMF_2025`, `SaakC_2023`; exploratory) | Within-study AUROC under 5-fold CV and LGO over the laboratory groups present (4 and 10, respectively) |
| | Tier 2B: LGO (18 groups), LOSO (22 studies), sensitivity | 18-group LGO (confirmatory); 22-study LOSO; LGO without optional thermization (*n* = 825, 540 keys); per-lab LGO across 7 mixed labs; 200 permutations | Within-study AUROC across 10 mixed studies vs. pooled AUROC |
| | Tier 3: curd technology and core/rind | LGO predictions stratified by curd technology; core ↔ rind transfer (*n* = 623 core, 218 rind; exploratory) | Technology-stratified and core/rind-transfer AUROC |
| **Non-sequencing benchmarks** | Recipe-only model (primary baseline) | *L*<sub>2</sub> logistic regression (`class_weight="balanced"`) on one-hot curd technology, starter type, milk species, cheese part, and 2 missingness flags | Predictability from declared recipe |
| | Sequencing-protocol model | *L*<sub>2</sub> logistic regression on DNA extraction kit, sequencing platform, standardized `log(1 + reads)`, median read length, and 2 missingness flags | Technical protocol confounding |
| **Microbiome models and controls** | CLR and presence/absence logistic regression | Nested-*C* *L*<sub>2</sub> logistic regression on SGBs in ≥ 2 training samples; CLR (*ε* = 10<sup>−4</sup> on 0–100% abundances) or binary detection | Linear compositional vs. presence/absence signal |
| | Tree ensembles (exploratory) | Random forest, histogram gradient boosting, XGBoost, LightGBM on CLR + presence/absence of SGBs in ≥ 5 training samples | Nonlinear taxon interactions |
| | Starter-masked and study-centered controls | (i) Zeroing 5 starter SGBs prior to CLR or binary presence/absence; (ii) label-free per-study CLR centering relative to the global training mean, applied to training studies and to each held-out study with *n* ≥ 5 (needs a batch of test profiles) | Sensitivity to starter species and study shift |
| **Fusion models** | Learned stacking (primary) | Balanced logistic meta-learner (*C* = 1.0) on up to 5-fold inner clipped logits `[10^-4, 1 - 10^-4]` of recipe-only and CLR models | Six confirmatory Holm contrasts |
| | Equal-weight, mixed-only stacking, and feature concatenation | Fixed 0.5/0.5 logit average; stacker fitted on mixed studies only; unified regularized model on CLR + 2× recipe features; no stacker could be fitted where inner splits lacked both classes (Tier 1A `MASTER_WP4_UNINA_1`, `WalshAM_2020`) | Robustness against single-class stacker distortion |

### 2. Archival Note: Set Transformer Sensitivity Arm Evaluated on the Unexpanded Cohort (*N* = 738)

Before the NCBI BioSample provenance audit recovered `GardonH_2025`, `SantAnnaMF_2025`, `FalardeauJ_2023`, and `SaakC_2023`, we evaluated a 3-layer pre-norm Set Transformer (embedding dimension *d* = 128; 4 attention heads; feed-forward width 256; GELU activation; dropout 0.2) on the unexpanded 20-study cohort (*N* = 738, 16 laboratory groups). That sensitivity arm was not retrained on the expanded 22-study cohort (*N* = 902) because nonlinear tree ensembles (`RF`, `HGB`, `XGBoost`, `LightGBM`) on *N* = 902 matched linear CLR logistic regression (`0.7118–0.7497` vs. `0.7483` under 18-lab LGO) while linear models remain directly interpretable and free of cross-cohort metric mixing. All main-text comparisons on *N* = 902 therefore exclude the unexpanded neural arm, whose complete *N* = 738 specification is archived here for transparency.

**Representation and dairy pretraining pool (*N* = 1,523):** Each metagenomic profile was encoded as a permutation-invariant set of up to 128 top-abundant detected SGBs from a fixed 971-SGB vocabulary (SGBs present in ≥ 3 samples of a sample-disjoint 37-study dairy pretraining pool of 1,523 cFMD v1.3.2 metagenomes, of which 207 profiles [13.6%] shared study origin with 8 strict-cohort studies). Each token summed four projected embeddings prior to `LayerNorm(128)`: a learned 128-d SGB identity embedding, a 64-d genus embedding (`64 → 128`), a 32-d KOfam functional vector (`32 → 128`; 278/971 SGBs matched via truncated SVD across 910 fermented-food MAGs and 8,531 KOs), and a continuous abundance encoding of `[ln(1 + x_it), sample-CLR(x_it)]` (`2 → 64 → GELU → 128`), followed by attention pooling (`128 → 64 → tanh → 1`) and a classification head (`LayerNorm → Dropout(0.25) → 64 → GELU → Dropout(0.2) → 1`). Masked pretraining ran 60 epochs (`AdamW`, learning rate `5 × 10^-4`, weight decay `10^-2`, cosine decay, batch size 128, gradient-norm clip 2.0) masking 25% of non-padding tokens. Fine-tuning ran 45 fixed epochs without early stopping (`AdamW`, learning rate `3 × 10^-4`, weight decay `2 × 10^-2`, cosine annealing, batch size 64, seeds `42, 123, 456`) under empirical risk minimization (ERM) or group-robust optimization (GroupDRO; Sagawa et al., 2019; exponentiated gradient step size `η_DRO = 0.05` over `(laboratory group × label)` domains).

**Summary *N* = 738 outcome and excluded 16-network study-identity probe:** Across the unexpanded *N* = 738 cohort (16-group LGO within-study AUROC), neither GroupDRO (`0.6951`, $\Delta = -0.0131$, $p_{\text{holm}} = 1.0000$) nor ERM (`0.7043`, $\Delta = -0.0039$, $p_{\text{holm}} = 1.0000$) improved over linear CLR logistic regression (`0.7082`), and an unpretrained Set Transformer scored `0.700` within studies (`0.820` pooled). A 5-fold linear probe predicting the 20 strict studies across out-of-fold LGO embeddings yielded `71.9%` accuracy for ERM and `74.6%` for GroupDRO against a `17.3%` majority baseline, but was excluded as representation-invariance evidence because fold ID alone predicted study at `63.8%` across 16 separately fine-tuned fold networks.

### 3. Cohort, Split, and Tuning Details

- **MetaRefSGB builds:** Profiles span Mar22 (12 studies, 309 profiles), Jan25 (6 studies, 329 profiles), and unlisted builds for `GardonH_2025`, `UNINA_SM_2025`, `SantAnnaMF_2025`, and `YasirM_2023` (264 profiles).
- **GardonH_2025 curd mapping:** Following Irlinger et al. (2024), *pâte pressée cuite* mapped to cooked curd, and pressed uncooked, blue, soft, and lactic curds to uncooked curd.
- **Unnamed product keys:** The 207 records that fell back to sample ID comprise 194 in single-class studies, 9 in `WalshAM_2020`, and 4 in `YangC_2021`.
- **Tier sample counts:** The non-UNINA laboratories in Tier 1B (*n* = 529) include 315 samples across 6 mixed labs. Core-versus-rind transfer (*n* = 623 core vs. 218 rind) excludes 61 samples labeled neither or both.
- **Within-study pairs per mixed laboratory (6,811 total):** UNINA 3,271; `GardonH_2025` 1,856; `WalshAM_2020` 684; `FalardeauJ_2023` 640; `SantAnnaMF_2025` 192; `WolfeBE_2014` 96; `SaakC_2023` 72.
- **Product keys shared across row-based splits:** In conformal technology hold-outs, 6 product keys (4 single-label and 2 dual-label) spanned technologies across train and test. Core-versus-rind transfer shared 10 product keys (6 in `GardonH_2025`, 3 in `SantAnnaMF_2025`, and 1 in `MASTER_WP4_TEAGASC_1`).
- **Inner tuning of *C*:** Inner grouping used laboratory group (≥ 4 groups), falling back to study (≥ 3) and then product key, selecting *C* by pooled inner AUROC. Inner tuning used up to 3 stratified group folds. When fewer than two folds were possible or no inner split held both classes, *C* defaulted to 0.05 (> 100 features) or 1.0; with one usable split, *C* was chosen on that split alone and stayed at the first grid value (0.01) if its pooled validation labels held one class. Tuning reused the outer-fold preprocessing; the stacker refitted transforms inside its inner folds but reused the outer *C*.
- **Starter-masked control:** The five masked starter SGBs were *Streptococcus thermophilus*, *Lactococcus lactis*, *Lactococcus cremoris*, *Lactobacillus helveticus*, and *Lactobacillus delbrueckii*.
- **Conformal splits inside UNINA:** 56/22/22 nominal and 54/22/24 realized, with 8 pasteurized calibration products (8–15 samples) per split. The pasteurized threshold was infinite in 1 of 5 splits at $\alpha = 0.10$ (the split with 8 calibration samples) and in all 5 splits at $\alpha = 0.05$; Table 3 reports mean coverage across the five splits.
- **Conformal quantile rule:** NumPy's "higher" quantile rule returns the $(k + 1)$-th order statistic whenever $k = \lceil (n_y + 1)(1 - \alpha) \rceil < n_y$, one calibration rank more conservative than the exact finite-sample quantile.

---

## Supplementary Figure S1. Cohort curation flow

<div class="fig-box">
<img src="figures/FS1_cohort_flowchart.png" alt="Supplementary Figure S1" />
<div class="fig-caption"><strong>Supplementary Fig. S1.</strong> Curation of the strict binary cohort (790 cFMD binary records plus 164 recovered profiles = 954 candidates; 52 excluded; <em>N</em> = 902) and of the external optional-heat-treatment PDO probe (201 records, 1 excluded, <em>n</em> = 200).</div>
</div>

## Supplementary Table S2. Prior Evidence Summary

| Analytical domain | Representative studies | Main matrix and validation design | Key finding relative to the present study |
|---|---|---|---|
| **Biochemical heat-treatment markers** | Pellegrino et al. (1997); Chávarri et al. (1998); EFSA et al. (2021); Todaro et al. (2021); Licitra et al. (2023); Sibono et al. (2024); Alewijn et al. (2018); Barbu et al. (2021) | ALP surveys, lactoperoxidase, volatile & metabolomic fingerprinting mostly within one cheese type | Heat gradients in large/cooked wheels and ovine/mold phosphatases break ALP limits; non-ALP markers lack cross-variety external confirmation |
| **Within-type vs. multi-type cheese microbiology** | Van Hoorde et al. (2010); Quigley et al. (2012); Delcenserie et al. (2014); Wolfe et al. (2014); Salazar et al. (2018); Reuben et al. (2023); Tzora et al. (2026) | Paired cheese comparisons vs. 137-type rind survey and 824/322-sample multi-study 16S meta-analyses | Within-type diversity differences often co-vary with producer; in pooled amplicons, experimental variables explain `55.6%` of genus variance and pasteurization explains `1.8%` in a separate ripening model |
| **Ecological origins & PDO debate** | Somers et al. (2001); Didienne et al. (2012); Bokulich and Mills (2013); Montel et al. (2014); Gatti et al. (2014); O'Sullivan et al. (2015); Quigley et al. (2016); Frétin et al. (2018); Kable et al. (2019); Fontana et al. (2023); Cocconcelli et al. (2023); Irlinger et al. (2024); Neviani et al. (2024); Alexa et al. (2024); Gardon et al. (2025); de Sant'Anna et al. (2025); Giagnoni et al. (2026) | Milk-to-cheese tracking, vat/plant biofilms, viable vs. total DNA, PDO microbial succession | NWC starters, plant house flora, heat-resistant NSLAB, and dead DNA reduce milk-origin signal in ripened cheese |
| **Curated resources & food ML** | Walsh et al. (2018, 2020); Markusková et al. (2021); Blanco-Míguez et al. (2023); Carlino et al. (2024); Magarelli et al. (2024); Valentino et al. (2025); Sabater et al. (2026); Liu et al. (2026); Sadurski et al. (2026); Dobrovolny et al. (2022) | cFMD (`2,533` food metagenomes; `0.97` food-category AUROC); single-study PDO classifiers (`0.92–0.93` AUROC); 15-laboratory ring trial of a species-identification metabarcoding assay | Strong internal classification when test cheeses come from training producers/studies; sequencing-based food tests can pass ring trials (Dobrovolny et al.), but, to our knowledge, no cross-laboratory recipe-benchmarked classifier for milk heat treatment has been tested this way |
| **Cross-study microbiome transfer & abstention** | Nygaard et al. (2016); Breiman (1996); Thomas et al. (2019); Wirbel et al. (2019, 2021); Topçuoğlu et al. (2020); Volkmann et al. (2019); Vovk (2013); Vovk et al. (2022); Barber et al. (2023); Dudek et al. (2024); Foxx and Rivers (2025); Romano et al. (2025); Zhang et al. (2026); Chen and Tyler (2020); Austin et al. (2025); Pope et al. (2025); Sagawa et al. (2019) | Cross-cohort clinical disease benchmarks (`CRC`, `Parkinson's`), city-origin metagenomes, omics vs. clinical baselines, conformal prediction | Cross-study generalization drops sharply, and leave-one-city-out origin error far exceeds 10-fold CV (Chen and Tyler); batch correction can mislead unbalanced cohorts, though DEBIAS-M improved cross-study prediction (Austin et al.); L2 logistic regression matched random forest in one cohort (median AUROC `0.680` vs. `0.695`; Topçuoğlu et al.); neural domain-robust methods did not consistently beat LightGBM across studies (Zhang et al.), but a pretrained microbiome language model beat baselines on independent studies (Pope et al.); shift breaks marginal coverage |

---

## Supplementary Table S3. Recipe-Matched Conditional Permutation Results (*N* = 902; Sensitivity Analysis)

All readouts used the identical fixed-*C* (*C* = 0.05) 18-group LGO CLR logistic regression pipeline from `run_phase1_v5.py`, shuffling product-label units 1,000 times strictly within `study × curd technology × starter culture` cells (`run_side_a_v5.py`, `H:/Amin_gouda/results_v5/`). Cells do not match milk species or cheese part, and an unreported technology or starter is its own code.

### S3A. Conditional Permutation Null vs. Observed AUROC (1,000 replicates)

| Readout | Observed AUROC | Recipe-matched null (mean ± SD) | *p*-value (`(k+1)/1001`) |
|---|---:|---:|---:|
| Within-study AUROC (6,811 pairs, 10 studies) | **0.7366** | 0.5922 ± 0.0374 | **0.0010** (0/1,000 ≥ obs) |
| Inside matched cells (14 cells, 2,901 pairs) | **0.7163** | 0.4997 ± 0.0626 | **0.0020** (1/1,000 ≥ obs) |
| Inside complete-metadata matched cells (8 cells, 929 pairs) | 0.6233 | 0.4972 ± 0.1118 | 0.1419 (141/1,000 ≥ obs) |
| Pooled AUROC | **0.8259** | 0.7146 ± 0.0345 | **0.0010** (0/1,000 ≥ obs) |

### S3B. Matched Cells Holding Both Milk Classes (14 cells, 2,901 sample pairs, 1,868 product pairs, 216 product units)

| Cell (`study \| technology \| starter`) | Complete metadata | Raw samples (units) | Past. samples (units) | Pairs | CLR AUROC |
|---|---|---:|---:|---:|---:|
| `GardonH_2025 \| Uncooked \| Unreported` | No | 104 (98) | 16 (16) | 1,664 | 0.778 |
| `FalardeauJ_2023 \| Uncooked \| Selected` | Yes | 16 (4) | 40 (11) | 640 | 0.633 |
| `SantAnnaMF_2025 \| Unreported \| Unreported` | No | 24 (2) | 8 (1) | 192 | 0.750 |
| `UNINA_SM_2025 \| Semicooked \| Selected` | Yes | 8 (8) | 17 (14) | 136 | 0.449 |
| `UNINA_SM_2025 \| Uncooked \| Selected` | Yes | 21 (21) | 5 (5) | 105 | 0.743 |
| `SaakC_2023 \| Unreported \| Unreported` | No | 6 (1) | 12 (2) | 72 | 0.431 |
| `WalshAM_2020 \| Semicooked \| Unreported` | No | 13 (1) | 3 (2) | 39 | 0.615 |
| `DeFilippisF_xxxx \| Uncooked \| Selected` | Yes | 2 (2) | 9 (3) | 18 | 0.444 |
| `DeFilippisF_xxxx \| Semicooked \| Selected` | Yes | 3 (3) | 3 (2) | 9 | 1.000 |
| `WolfeBE_2014 \| Semicooked \| Selected` | Yes | 3 (3) | 3 (3) | 9 | 1.000 |
| `CM_UNINA_FFOOD \| Uncooked \| Selected` | Yes | 2 (2) | 3 (3) | 6 | 0.500 |
| `WalshAM_2020 \| Uncooked \| Selected` | Yes | 6 (1) | 1 (1) | 6 | 1.000 |
| `WolfeBE_2014 \| Unreported \| Selected` | No | 1 (1) | 3 (3) | 3 | 1.000 |
| `UNINA_SM_2025 \| Semicooked \| Unreported` | No | 2 (2) | 1 (1) | 2 | 1.000 |

### S3C. Biomarker Prevalence Direction Inside the 14 Matched Cells (216 product units; any detection per unit, weighted by raw × pasteurized product pairs)

| Taxon | Product-pair-weighted diff. (raw − past.) | Cells (raw > past. / past. > raw) | Units present | Matches unexpanded (`v4`) direction | Matches current mixed-study direction |
|---|---:|---|---:|---|---|
| *Enterococcus faecalis* | +0.589 | 8 / 0 | 101 | Yes | Yes |
| *Lacticaseibacillus paracasei* | +0.404 | 7 / 2 | 135 | Yes | Yes |
| *Lacticaseibacillus rhamnosus* | +0.231 | 4 / 1 | 41 | Yes | Yes |
| *Brevibacterium aurantiacum* | +0.105 | 11 / 2 | 172 | Yes | Yes |
| *Schleiferilactobacillus harbinensis* | +0.077 | 6 / 1 | 25 | Yes | Yes |
| *Leuconostoc mesenteroides* | +0.050 | 9 / 4 | 152 | Yes | Yes |
| *Limosilactobacillus fermentum* | +0.026 | 3 / 0 | 6 | Yes | Yes |
| *Lacticaseibacillus casei* | +0.011 | 3 / 1 | 4 | Yes | Yes |
| *Lactococcus lactis* | +0.006 | 4 / 2 | 206 | Yes | Yes |
| *Lactobacillus delbrueckii* | −0.041 | 3 / 5 | 65 | Yes | No (mixed +0.030) |
| *Thermus thermophilus* | 0.000 | 1 / 2 | 3 | Tie | No difference in cells (mixed −0.090) |
| *Streptococcus raffinosi* | 0.000 | 0 / 0 | 0 | Absent from all 14 cells | Absent (mixed −0.023) |

*Notes:* The `v4` column compares with the 6-study pre-audit cohort. The last column compares with the mean per-study product prevalence difference across the 10 current mixed studies: 9 of 12 taxa match, 1 reverses, and 2 show no within-cell difference.

---

## Supplementary Table S4. Top 12 species-level genome bins (SGBs) ranked by exact linear SHAP attribution across 902 cheeses, with 10-mixed-study consistency

| Species (MetaPhlAn 4 SGB) | Guild | Mean LGO *β* ± SD | SHAP | Raw prev. (%) | Past. prev. (%) | Mixed direction (raw>past / past>raw) | Note |
|---|---|---:|---:|---:|---:|---|---|
| *Lactobacillus delbrueckii* | Starters | +0.398 ± 0.353 | 0.455 | 47.3 | 44.3 | 5/10 / 5/10 | Masked starter |
| *Lacticaseibacillus paracasei* | NSLAB | +0.252 ± 0.157 | 0.339 | 75.6 | 61.4 | 5/10 / 2/10 | Top NSLAB SHAP |
| *Leuconostoc mesenteroides* | Starters | +0.215 ± 0.124 | 0.329 | 59.1 | 41.9 | 6/10 / 3/10 | Adjunct / vat taxon |
| *Enterococcus faecalis* | NSLAB | +0.180 ± 0.141 | 0.229 | 35.5 | 12.1 | **8/10 / 0/10** | Strongest in-cell shift (+0.589) |
| *Limosilactobacillus fermentum* | NSLAB | +0.169 ± 0.074 | 0.222 | 20.9 | 1.5 | **5/10 / 0/10** | Exploratory NSLAB |
| *Lactococcus cremoris* | Starters | −0.170 ± 0.111 | 0.217 | 82.9 | 66.0 | 4/10 / 3/10 | Masked starter |
| *Brevibacterium aurantiacum* | Rind/smear | −0.146 ± 0.127 | 0.215 | 83.5 | 63.3 | 7/10 / 2/10 | Smear taxon |
| *Corynebacterium casei* | Rind/smear | +0.173 ± 0.220 | 0.195 | 54.9 | 32.3 | 6/10 / 2/10 | Smear taxon |
| *Glutamicibacter arilaitensis* | Rind/smear | −0.218 ± 0.193 | 0.193 | 38.3 | 35.7 | 6/10 / 3/10 | Smear taxon |
| *Lactococcus laudensis* | Ungrouped | −0.193 ± 0.192 | 0.191 | 33.4 | 32.5 | 2/10 / 6/10 | Psychrotrophic LAB |
| *Streptococcus raffinosi* | Ungrouped | −0.139 ± 0.102 | 0.183 | 2.7 | 5.0 | 0/10 / 1/10 | Rare; described from human milk (Nguyen et al., 2024) |
| *Thermus thermophilus* | Ungrouped | −0.275 ± 0.200 | 0.180 | 3.0 | 12.0 | 2/10 / 2/10 | 48 past. vs. 19 raw detections; 10 of the 48 from the pink-defect cohort (Quigley et al., 2016) |

---

## Supplementary Data Files (`tables/`)

- **Table T1 (`tables/T1_strict_22study_cohort.csv/.md`):** Complete 22-study metadata summary (`N = 902`, `552` product keys, BioProject accessions, curd technologies, starters). Systematic sample-by-sample audit of whether original cFMD heat-treatment declarations derive from vat logs or PDO product rules remains incomplete beyond the four studies verified against NCBI BioSample and source papers (`FalardeauJ_2023`, `SaakC_2023`, `GardonH_2025`, `SantAnnaMF_2025`).
- **Table T2 (`tables/T2_benchmark_primary_and_exploratory.csv/.md`):** Classical ΔAUROC contrasts (`202` rows across all validation tiers and fusion combiners: learned stacking, equal-weight fusion, mixed-only stacking, and feature concatenation). In Tier 1A `MASTER_WP4_UNINA_1` and `WalshAM_2020`, no stacker could be fitted; their mixed-only stacking rows repeat the equal-weight fallback and are not independent fits.
- **Table T3 (`tables/T3_conformal_operating_characteristics.csv/.md`):** Complete 36-configuration Mondrian conformal summary (`CLR logistic regression` and `learned stacking` across `α = 0.05` and `0.10`).
- **Table T4 (`tables/T4_top_sgbs_within_mixed_audit.csv/.md`):** Top 25 SHAP-ranked SGBs plus *Lacticaseibacillus rhamnosus* (rank 27) with 18-fold LGO coefficients, 10-mixed-study product prevalences, and corrected *Thermus thermophilus* cohort annotation (`is_kit_contaminant_risk = False`).

## Supplementary Table S5. Exploratory ΔAUROC Contrasts Not in the Holm Family (*N* = 902)

| Contrast (*n* \| product keys) | Scope | Baseline (recipe) | Comparator | ΔAUROC [95% CI] | *p*<sub>boot</sub> |
|---|---|---:|---:|---|---:|
| 5-fold CV, GardonH_2025 (132 \| 126)* | Single study | 0.6444 | Learned stack 0.9041 | +0.2597 [+0.1269, +0.3961] | 0.0004 |
| 4-fold CV, FalardeauJ_2023 (56 \| 15) | Single study | 0.5000 | Learned stack 0.2328 | −0.2672 [−0.4531, −0.0265] | 0.0346 |
| Selected non-cooked LGO (168 \| 97) | Within-study | 0.4983 | Equal-weight 0.7437 | +0.2454 [+0.1004, +0.3472] | 0.0030 |
| Complete metadata LGO (445 \| 199) | Within-study | 0.6043 | Learned stack 0.7715 | +0.1672 [+0.0110, +0.3039] | 0.0392 |
| 18-lab LGO (902 \| 552) | Within-study | 0.7458 | Mixed-only stack 0.8343 | +0.0885 [+0.0238, +0.1504] | 0.0090 |
| 22-study LOSO (902 \| 552) | Within-study | 0.7522 | Learned stack 0.8400 | +0.0877 [+0.0194, +0.1531] | 0.0166 |
| No opt. thermization LGO (825 \| 540) | Within-study | 0.7214 | Learned stack 0.8215 | +0.1000 [+0.0185, +0.1803] | 0.0184 |

*Notes:* Asterisks (\*) mark studies in which starter culture is unreported, reducing the recipe-only baseline toward 0.50. Complete metadata LGO excludes GardonH_2025, SantAnnaMF_2025, and SaakC_2023. These contrasts are exploratory and carry no Holm adjustment; the confirmatory family (*m* = 6) is in main-text Table 2. On selected non-cooked LGO, learned stacking scored 0.6808.

---

## Supplementary Table S6. Class-Conditional Conformal Operating Characteristics for UNINA → All Other-Lab Targets ($\alpha = 0.10$, *N* = 902)

| Split (*n* cal raw/past.; *n* test) | Model | Overall cov. | Raw cov. | Past. cov. | Mean set size | No call (%) | Empty (%) | Single-call acc. (%) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Lab shift: UNINA → others, all (116.8/22.4; 529) | CLR logistic reg. | 0.781 | 0.659 | 0.999 | 1.46 | 45.9 | 0.0 | 59.3 |
| Lab shift: UNINA → others, all (116.8/22.4; 529) | Learned stacking | 0.884 | 0.847 | 0.952 | 1.43 | 42.8 | 0.0 | 79.2 |

*Notes:* Rows use all non-UNINA test profiles (*n* = 529); main-text Table 3 gives the mixed-study subset (*n* = 315). Fig. 4B labels the learned-stacking point of this split.

---

## References cited only in the Supplementary Material

All other references are listed in the main manuscript.

- Austin, G.I., Brown Kav, A., ElNaggar, S., Park, H., Biermann, J., Uhlemann, A.-C., et al., 2025. Processing-bias correction with DEBIAS-M improves cross-study generalization of microbiome-based prediction models. *Nat. Microbiol.* 10, 897–911. https://doi.org/10.1038/s41564-025-01954-4
- Chen, J.C., Tyler, A.D., 2020. Systematic evaluation of supervised machine learning for sample origin prediction using metagenomic sequencing data. *Biol. Direct* 15, 29. https://doi.org/10.1186/s13062-020-00287-y
- Nguyen, H.V., Trinh, A.T.V., Bui, L.N.H., Hoang, A.T.L., Tran, Q.T.L., Trinh, T.T., 2024. *Streptococcus raffinosi* sp. nov., isolated from human breast milk samples. *Int. J. Syst. Evol. Microbiol.* 74, 006442. https://doi.org/10.1099/ijsem.0.006442
- Pope, Q., Varma, R., Tataru, C., David, M.M., Fern, X., 2025. Learning a deep language model for microbiomes: The power of large scale unlabeled microbiome data. *PLoS Comput. Biol.* 21, e1011353. https://doi.org/10.1371/journal.pcbi.1011353
- Sagawa, S., Koh, P.W., Hashimoto, T.B., Liang, P., 2019. Distributionally robust neural networks for group shifts: On the importance of regularization for worst-case generalization. *arXiv*. https://doi.org/10.48550/arxiv.1911.08731
