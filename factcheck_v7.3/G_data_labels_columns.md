# G. Data, labels, metadata columns, overrides, product keys and supplementary CSVs (v7.3 fact check)

**Scope.**
- **Source:** cFMD v1.3.2, extracted to `SegataLab-cFMD-670b32b/`: `cFMD_metadata.tsv`, `cFMD_datasets.tsv`, `cFMD_metadata_rules.tsv`, and the per-study `cFMD_data/<study>/*` files (`*_additional_cheese_metadata.tsv`, `*_metadata.tsv`, `*_taxonomic_profiles.tsv`).
- **Code:** `scripts/run_phase1_v5.py` (`load_cfmd_cohort`, `make_meta_features`, `make_tech_features`, `fit_predict_fold`, `run_group_leaveout`, `stratified_product_split`), `scripts/build_v5_overrides.py` and `label_overrides/v5_label_overrides.csv`.
- **Outputs:** `results_v5/oof/*.csv` and `results_v5/phase1_facoltative_v3.csv`.
- **Paper files:** `paper_v7.3/tables/T1-T4` (byte-identical to the copies in `IJFM_SUBMISSION_LATEX/supplementary/`), `manuscript_ijfm_cas_sc.tex` and `SUPPLEMENTARY_MATERIAL_IJFM_v7.md`.
- **External sources:**
  - ENA portal and browser API, for run, sample and study records and submitting centres.
  - NCBI E-utilities, for BioSample attributes and PMC full texts: Saak 2023, Falardeau 2023, Fontana 2023, Bertuzzi 2018 and Wolfe 2014.
  - Europe PMC, for the de Sant'Anna 2025 and Gardon 2025 abstracts.
  - The MetaCheeseDB metadata page (magliulo.github.io/metacheesedb). It is the data dictionary for the cheese-specific fields. `cFMD_metadata_rules.tsv` does not define those fields.

Nothing was edited except this report. Scratch scripts are in `/tmp/claude-0/s/062788710400/scratchpad/audit_G/` (a01-a35).

**Reconstruction check.** I re-implemented `load_cfmd_cohort` on the extracted folder. It gives 954, then −36 Pfefer, −13 thermised and −3 unmatched, for **902** profiles: 656 raw, 246 pasteurized, 22 studies, 18 groups and 552 keys. The rebuild is identical, row by row, to `oof_Tier2B_LGO.csv` on dataset, sample, prod_key, lab_group, pasteurization, thermisation, technology, starter and y_raw (0 differences). It is also identical to `phase1_facoltative_v3.csv`: 200 rows, with the same milk_processing values.

**Sensitivity re-fits.** These were light: single-thread, logistic models only, using the repo's own `fit_predict_fold(only_primary_stack=True)`, a few seconds each. Before changing anything, I reproduced the published fits:
- The confirmatory Tier 1A UNINA_SM_2025 contrast: recipe 0.8954, stack 0.9524, Δ +0.0570, p_boot 0.0234. The OOF max |diff| was ≤ 2e-4.
- The three per-lab LGO folds:
  - WalshAM_2020: 0.9320 / 0.5775 / 0.8626.
  - WolfeBE_2014: 0.7292 / 0.9375 / 0.9792.
  - SaakC_2023: 0.5000 / 0.5139 / 0.5139.

**Bottom line.**
- **Labels hold up.**
  - The code reads every column correctly.
  - y_raw = (pasteurization == "No") agrees with cFMD `milk_processing` for all 790 binary records.
  - No strict profile carries a label that contradicts a raw-only or pasteurized-only PDO rule.
  - All 238 override rows match NCBI BioSample, ENA and the source papers, except that one SantAnnaMF run is assigned to the wrong cheese.
- **Three problems would change reported numbers:**
  - Within-study leakage between the rind and core of the same pecorino wheels in the confirmatory UNINA_SM_2025 contrast.
  - Laboratory grouping that does not follow the paper's own UNINA merge rule (TEAGASC, Parma).
  - Six smear-culture-mix samples that are counted as "cheese".

## 1. Problems (CRITICAL first)

| # | Item | Evidence (file, rows, values) | Severity | Exact fix |
|---|---|---|---|---|
| C1 | **Confirmatory Tier 1A UNINA_SM_2025 is inflated by splitting the rind and core of the same cheese across CV folds** | **Keys:** in UNINA_SM_2025, `Pecorino_parte_esterna` (outer part, Rind: SRR34821029 = ENA alias Mauriello_C4 and SRR34821023 = Mauriello_D1) and `Pecorino_parte_interna` (inner part, Core: SRR34821028 = Mauriello_C5 and SRR34821020 = Mauriello_D2) are two product keys. All four profiles are pasteurized. The consecutive IDs pair them as the outer and inner parts of two wheels.<br>**Fold placement:**<br>- Tier 1A 5-fold CV: fold 2 vs fold 4.<br>- Pooled 10-study CV: fold 0 vs fold 2.<br>- In-UNINA conformal: different partitions in 3 of 5 seeds (42: cal/test, 44: train/cal, 46: test/train).<br>**Re-fit with the two keys merged (nothing else changed):**<br>- Recipe 0.8973, CLR **0.7497** (published 0.8795), stack 0.8481.<br>- **Δ −0.0492** [−0.188, +0.071], p_boot 0.651. Published: +0.0570, p 0.0234.<br>- Over 10 shuffled partitions: Δ +0.060 ± 0.017 → +0.014 ± 0.015, and CLR 0.900 → 0.752.<br>- Fixed-C CLR over 20 partitions: 0.890 ± 0.023 → 0.741 ± 0.020. The shift is therefore not partition noise.<br>**Holm (m = 6) with the corrected p:**<br>- UNINA_SM: 0.117 → 1.000.<br>- **18-group LGO: 0.1272 → 0.159**. The Abstract, Results 3.3 and Table 2 print "Holm p = 0.127". | CRITICAL | 1. Build prod_key from a normalised name that strips sampled-part suffixes (`_parte_esterna`, `_parte_interna`); in practice merge them into one key `UNINA_SM_2025\|\|Pecorino_parte_esterna_interna`.<br>2. Re-run Tier 1A UNINA_SM, the pooled 10-study CV, the in-UNINA conformal splits (Table 3) and the permutation nulls.<br>3. Update Table 2 rows "Confirmatory 1" and "Confirmatory 4" (p_holm), the Abstract "(0.829 vs. 0.746 recipe, Holm p = 0.127)", Results L211 "p_holm ≥ 0.1170", Fig. 2A, Supp. S5 and T2. |
| C2 | **Laboratory groups break the paper's own merge rule** ("Five datasets from the University of Naples Federico II were merged into one UNINA laboratory group so facility signatures could not leak into test folds", Methods 2.1) | **Code:** `lab_group` = "UNINA" for the 5 UNINA datasets and `dataset_name` for everything else.<br>**TEAGASC (5 datasets kept as 5 groups).** ENA submitting centre is "Teagasc Food Research Centre" for: WalshAM_2020 (PRJEB32768, titled "Cotter lab CS study"), BertuzziAS_2018 (PRJEB15423), QuigleyL_2016 (PRJEB6952) and LeechJ_2020 (PRJEB35321, "Cotter Lab FF study"). The MASTER_WP4_TEAGASC_1 BioSamples were submitted by TEAGASC.<br>**Parma (2 datasets kept as 2 groups).** FontanaF_2023 (PRJNA865096) and MilaniC_2019 (PRJNA482503) were both submitted by "University of Parma".<br>**Arguable case.** WolfeBE_2014 and SaakC_2023 share the PI (R.J. Dutton) and Jasper Hill cheeses (Saak 2023 acknowledgements; Wolfe "Jasper_Hill_Farm" key), but come from different institutions.<br>**Counts under the paper's rule:** 13 groups instead of 18. Mixed labs stay at 7 (6 if Dutton is merged).<br>**Full-LGO re-fit (same code, primary path).**<br>- My 18-group rerun: within-study recipe 0.7458, CLR 0.7507, stack 0.8284, Δ +0.0827, p 0.0334. Published: 0.7458 / 0.7483 / 0.8290 / +0.0832 / 0.0318.<br>- With 13 groups: recipe 0.7464, CLR 0.7430, stack 0.8321, **Δ +0.0857 [+0.021, +0.149], p_boot 0.0090**.<br>- With WalshAM_2020 held out together with the other TEAGASC data: stack 0.8626 → 0.9444 and CLR 0.5775 → 0.6023 (recipe 0.9320). Walsh's per-lab Δ in the k = 7 random-effects analysis goes from −0.069 to +0.012.<br>**Combined with C1,** the LGO Holm p would be about 0.009 × 5 = **0.045**. That would reverse "did not survive Holm adjustment". | CRITICAL (changes counts and the primary LGO statistics; the direction favours the paper) | 1. Either merge `TEAGASC` = {WalshAM_2020, BertuzziAS_2018, QuigleyL_2016, LeechJ_2020, MASTER_WP4_TEAGASC_1} and `PARMA` = {FontanaF_2023, MilaniC_2019}, and state the decision for Dutton; or justify in Methods why datasets from the same institution are treated as separate labs.<br>2. Re-run LGO, the k = 7 random-effects analysis, Holm and the permutations.<br>3. Replace "18 laboratory groups" in the Abstract, Methods 2.1, the Table 1 total row, Fig. 7 legend, FS1 and the supplement. |
| C3 | **6 of the 42 BertuzziAS_2018 "cheese" profiles are commercial smear-culture mixes, not cheese** | ENA PRJEB15423 library names for ERS2032125-ERS2032130 (runs ERR2212303-308; aliases D1-D3 and S1-S3) are `D_mix_ReplicateA-C` and `S_mix_ReplicateA-C`. Bertuzzi et al. 2018 (PMC5790873) describes "two commercial smear-culture mixes ... replicates of three analyses [DA, DB, DC and SA, SB, SC]".<br>cFMD codes these profiles as type = cheese, pasteurization = Yes. The other 36 are Control, D and S smears × days 0/18/24/30 × 3 replicate trials on Cheddar curd.<br>The paper excluded PfeferT because its profiles are "enrichment broths rather than native cheeses". The same rule applies here.<br>OOF-subset effect (no refit): pooled LGO AUROC CLR 0.8207 → 0.8165 and stack 0.8764 → 0.8733. The six profiles are pasteurized training data in every other fold and in the full-cohort SHAP fit. | CRITICAL (N 902 → 896 and pasteurized 246 → 240 everywhere; AUROC effect expected small) | 1. Exclude ERS2032125-ERS2032130 as non-cheese.<br>2. Change the arithmetic to "954 − 36 − 6 − 13 − 3 = 896".<br>3. Change BertuzziAS_2018 in Table 1, T1, FS1 and Fig. 1/7 to 36 profiles and 36 keys, and re-run. |
| M1 | **The product-key description overstates control of replicates** | **Paper:** Methods says "Product keys paired study with verified cheese or wheel identifiers" and "replicates sharing a product key never crossed training and test sets"; the Introduction says "after controlling for product replicates".<br>**Keys are mixed types:**<br>- Producer (WolfeBE commercial_name: `Jasper_Hill_Farm` covers Bayley Hazen Blue (raw) and Moses Sleeper (pasteurized); also `Cricket_Creek_Farm`, `Spring_Brook_Farm`).<br>- Product type (WalshAM "Cheddar" = 24 profiles of about 21 cheeses; CM_UNINA_FFOOD "Parmigiano_Reggiano" = 39).<br>- Wheel (GardonH).<br>- Sample ID (207).<br>**The same physical cheese under different keys:**<br>- WalshAM: CS_32/CS_R32 (ERS3466764/ERS3466772), CS_41/CS_R41 (ERS3466767/ERS3466775) and CS_47/CS_R47 (ERS3466779/ERS3466790), all unnamed smoked cheese. CS_42 (ERS3466738, unnamed) vs CS_R42 (ERS3466749, key "Mild"). All 4 pairs are split across pooled-CV folds. Walsh 2020 reports 77 samples from 55 cheeses.<br>- LeechJ FS00a/FS00b (ERS3967688 rind, ERS3967689 core of one wagashi).<br>- C1 and M2.<br>**Same producer, different keys:** 14 GardonH producers (29 profiles, e.g. AOP7_A1/A2 and AOP7_D1/D2). 13 of them are split across Tier 1A folds.<br>**Same PDO:** all 32 GardonH PDOs with more than one key are split across folds.<br>**Ripening-age names as separate keys:** Trentingrana_12/13/14/18/22/24_M; Caciocavallo_Silano/_1M/_2M; Pecorino_Sardo_12_M/_24_M; 19 grana keys for 45 profiles.<br>**Overall:** in the pooled 10-study CV, 258 of 640 test profiles (40.3%) have a profile of the same study, cheese type and label in the training folds.<br>**GardonH Tier 1A re-fit with PDO grouping (exploratory):** recipe 0.665 → 0.595, CLR 0.854 → 0.830, stack 0.905 → 0.841; Δ stable (+0.241 → +0.246).<br>LGO, LOSO and Tier 1B are not affected. | MAJOR | 1. Methods: "Product keys combined study with the most specific identifier available (wheel: GardonH_2025; cheese: FalardeauJ_2023, SaakC_2023, SantAnnaMF_2025; producer: WolfeBE_2014; product name: UNINA, WalshAM_2020) and fell back to sample ID for 207 records."<br>2. Replace "replicates sharing a product key never crossed" with "... ; rind/core or ripening-time profiles of one cheese stored under different names or sample IDs (e.g., 4 WalshAM_2020 cheeses, 2 UNINA_SM_2025 pecorino wheels, 1 LeechJ_2020 wagashi) could cross within-study CV folds; LGO/LOSO are unaffected".<br>3. Preferably merge CS_n/CS_Rn, FS00a/b and the part suffixes, and re-run Tier 1A and the pooled CV. |
| M2 | **SantAnnaMF_2025 description is wrong (SRR30729963)** | ENA run SRR30729963 has library_name **`WCS2`** (cheese W, Core, Standard extraction, month 2). It is attached to BioSample SAMN43831278 ("raw_milk_C_core_month_2"), which SRR30729946 (library `CCS2`) also uses. Cheese W core month 2 is otherwise missing, and cheese C core month 2 appears twice. So this is a W sample linked to the wrong BioSample, not a second run of cheese C.<br>The 32 profiles are 16 physical samples, each extracted twice:<br>- Library suffix S = standard extraction; M = lytic extraction. The de Sant'Anna 2025 abstract says the study was "comparing a standard and lytic method of DNA extraction".<br>- Cheeses C and W: months 1-3; cheese P: months 1-2.<br>cFMD subtype "day_1/2/3" corresponds to BioSample "month_1/2/3" (collected 2023-08, -09 and -10). 15 of 32 profiles have cFMD filtered = yes (M3). The names "Alpine_C/Alpine_W" were invented in the override; no source says "Alpine". | MAJOR (text and key; LGO effect negligible) | 1. Methods item 2: "One cheese-W core profile (SRR30729963, SRA library WCS2) is linked in SRA to the cheese-C BioSample SAMN43831278 and was assigned to cheese W. The 32 profiles are 16 cheese samples (3 cheeses, core and rind, 2-3 ripening months), each extracted with a standard and a lytic DNA protocol."<br>2. Limitation 3: replace the BioSample sentence with this technical-duplicate statement.<br>3. Override: set commercial_name to the W key for SRR30729963 and rename the keys `Cheese_C`, `Cheese_W`, `Cheese_P`. |
| M3 | **cFMD QC flag ignored** | cFMD README and rules: `filtered` = yes means "food samples excluded from following analysis (e.g. with less than 1e08 basis)". The pipeline never reads this column.<br>**Retained:** 19 strict profiles (0.14-1.05 M reads):<br>- SantAnnaMF 15 (11 raw, 4 pasteurized): SRR30729946, -49, -51, -52, -58, -59, -62, -64, -65, -67, -69, -70, -73, -75, -77.<br>- CM_UNINA_FFOOD FFOOD_306, FFOOD_307, FFOOD_349 (Parmigiano Reggiano).<br>- MASTER_WP4_UNINA_1 PA107_73419 (Parmigiano Reggiano).<br>Also 2 probe profiles: FFOOD_398 and SRR34821026.<br>**Dropped silently:** the 3 strict and 1 probe filtered records that have no profile.<br>**OOF-subset effect:** LGO within-study CLR 0.7483 → 0.7464, recipe 0.7458 → 0.7500, stack 0.8290 → 0.8282. SantAnnaMF per-lab CLR 0.849 → 0.827 (13 raw / 4 pasteurized left). | MAJOR | Either exclude all filtered = yes profiles (N −19) and report this, or add to Methods: "19 retained profiles fall below cFMD's 1e8-base QC threshold (15 SantAnnaMF_2025); excluding them changed LGO within-study CLR AUROC by −0.002". |
| M4 | **"200 optional-heat-treatment PDO cheeses / PDO profiles" is not accurate** | At least **38 of the 200** are not PDO products:<br>- MASTER_WP4_UNINA_2: Caciotta_di_capra × 8.<br>- WalshAM_2020: 14 unnamed Irish artisanal cheeses (7 blue, 4 hard, 3 stretched-curd).<br>- UNINA_SM: Caciotta, Caciofiore, Mature_coloured_cheddar, Double_Gloucester, Red_Leicester, Wensleydale_Cranberry, Heumilch_Bergkaese (TSG), Pecorino_stagionato_di_Amaseno; PGI Los_beyos × 3 and Queso_Castellano_PGI.<br>- DeFilippisF Caciotta_sarda; MASTER_WP4_UNINA_1 Caciotta_toscana_affumicata_nel_fieno; CM Provolone_artigianale_senza_starter; YasirM jibneh.<br>Of the "78 pasteurized-declared PDO profiles from training laboratories", 36 are non-PDO. Raw calls: 26 of 42 PDO-named profiles vs 8 of 36 non-PDO. MetaCheeseDB: "'Facoltative' indicates that the feature is allowed/optional within a production disciplinary". cFMD also gives "Facoltative" to raw-only PDOs (M5). | MAJOR | Replace the wording in the Abstract, Introduction L81, Methods L96/L181, Results L269 and FS1 with: "200 profiles whose cFMD/MetaCheeseDB pasteurization field is 'Facoltative' (heat treatment optional under the product specification; mostly PDO-named, at least 38 non-PDO, PGI or unnamed)". Report the 34/78 split as PDO 26/42 vs non-PDO 8/36. |
| M5 | **The probe's declared labels contain known errors, and these enter the headline numbers** | - FFOOD_317 `Grana_Padano_DOP_oltre_24_mesi`: declared Pasteurized, but Grana Padano PDO is raw-milk only (12 strict profiles of the same name are No/Raw). CLR p_raw 1.000, CERTIFY_RAW. It is counted among "34 of 78 pasteurized-declared called raw".<br>- FFOOD_340 `Fontina`: declared Pasteurized; Fontina PDO is raw-only (the 8 other Fontina profiles are No/Raw). p_raw 1.000, CERTIFY_RAW.<br>- SRR34820943 `Wensleydale_Cranberry`: declared Raw, but this flavoured commercial cheese is normally made from pasteurized milk. p_raw 0.103, CERTIFY_PAST. It is the single "1 pasteurized" call among raw-declared profiles.<br>Removing these: 34/78 (43.6%) → 32/76 (42.1%), and "1 pasteurized" → 0. | MAJOR | Flag or remove the three in Results L269 and the Abstract ("43.6%"), or add: "two pasteurized-declared calls (Grana Padano DOP, Fontina) concern raw-milk-only PDOs, and the only pasteurized call on a raw-declared profile is a flavoured Wensleydale". |
| M6 | **T1 accession for MASTER_WP4_TEAGASC_1 is wrong, not just mistyped** | T1 gives "PRGEB63604, PRJNA1094419", copied from `cFMD_datasets.tsv`; per-sample `project_accession` also reads "PRGEB63604".<br>PRJEB63604 does exist (ENA: "The food-associated resistome is shaped by processing and production environments", IATA-CSIC; TEAGASC; 105 samples, 109 runs). However, it contains **none** of the 156 cFMD MASTER_WP4_TEAGASC_1 samples.<br>All 8 strict Mozzarella BioSamples (ERS17785789-92, ERS17785807, ERS17785809-11; e.g. SAMEA115120946) carry the attribute "project name = **PRJEB70611**" (ENA project titled "cFMD", IATA-CSIC; TEAGASC, first public 2024-12-20). No public runs were found there on 2026-12-18.<br>Similar dataset-level accessions elsewhere: all 119 strict CM_UNINA_FFOOD profiles are in PRJNA1206071 (not PRJNA1054326), and all 48 MASTER_WP4_UNINA_2 profiles are in PRJNA997801. | MAJOR | T1 (csv and md, both copies, and the generator `paper_v7.1/scripts/generate_paper_figures_v7.py write_clean_tables`): set MASTER_WP4_TEAGASC_1 to "PRJEB70611 (BioSamples ERS17785789-ERS17785811; reads distributed via cFMD v1.3.2)"; CM_UNINA_FFOOD to "PRJNA1206071"; MASTER_WP4_UNINA_2 to "PRJNA997801". Use per-sample accessions rather than `cFMD_datasets.tsv`. |
| M7 | **Milk-species recipe feature inherits cFMD errors; Table 1 milk column is incomplete** | Strict cohort:<br>- CM_UNINA_FFOOD FFOOD_248 and FFOOD_281 (`Water_buffalo_mozzarella`) are coded Cow.<br>- FFOOD_321 and FFOOD_323 (`Pecorino_Toscano`), FFOOD_328 (`Pecorino_Sardo`) and FFOOD_407 (`Pecorino_Sardo_24_M`; FFOOD_405 `_12_M` is Sheep) are coded Cow.<br>- WolfeBE 894_Twig_Tomme ("Twig_goat_tomme") is coded Cow.<br>Probe: FFOOD_224 buffalo mozzarella is coded Sheep and FFOOD_226 Pecorino_Carmasciano is coded Water_buffalo, an apparent swap.<br>Table 1 lists CM_UNINA_FFOOD as "Cow, Mixed, Sheep", which omits water buffalo. | MAJOR (recipe features for 7 strict profiles; small numeric effect) | Correct milk_source for these 9 profiles in an override file. Re-run the recipe and stack models (or state the issue under Limitations). Change the Table 1 CM_UNINA_FFOOD entry to "Cow, Mixed, Sheep, Water buffalo". |
| m1 | Sequencing-protocol features: vocabulary not harmonised | **Kit:** one Qiagen PowerFood kit appears under 4 labels: `PowerFood` (164), `DNeasy_PowerFood_Microbial_Kit` (128), `Neasy_PowerFood_microbial_kit` (56) and `DNeasy_PowerFood_Kit` (6).<br>**Platform:** `Illumina NovaSeq 6000` (GardonH, 132) vs `Illumina_NovaSeq_6000` (300); `NextSeq 500` (SantAnna, 32) vs `NextSeq_500` (151); `HiSeq X Ten` (86) vs `Illumina HiSeq X` (1); `Illumina MiSeq` (1) vs `Illumina_MiSeq` (145).<br>**Outside the rules file:** 8 of 15 kit values and 6 of 12 platform values are not in the `cFMD_metadata_rules.tsv` vocabulary.<br>**Missing kit:** the kit is missing for all 119 CM_UNINA_FFOOD profiles. It becomes a `__MISSING__` level, which identifies the study, and has no flag.<br>**Constant flags:** n_of_reads and median_read_len are complete (902/902), so the "two missingness flags" are always 0.<br>**Confound:** in UNINA_SM_2025 the platform is confounded with the label (`Illumina HiSeq 4000`: 13/13 raw). | MINOR | Harmonise these strings before one-hot encoding, or state "kit and platform strings were used as given in cFMD (one kit and four platforms appear under two to four spellings); read-depth and read-length missingness flags were constant". |
| m2 | Supp. §2: "Core-versus-rind transfer ... excludes 61 samples labeled neither or both" | All 61 are labelled `Core_AND_rind` (WalshAM 55, YangC 6); none is unlabeled. For WalshAM, the ENA aliases `CS_R<n>` (15 strict profiles) are separate rind samples of the cheeses `CS_<n>`. | MINOR | Change to "excludes 61 profiles coded Core_AND_rind in cFMD (WalshAM_2020 55, YangC_2021 6; WalshAM aliases CS_R<n> indicate rind samples)". |
| m3 | Thermisation is unreported for 26 strict profiles | WalshAM 24 (13 raw Tomme, 11 pasteurized), DeFilippisF 1 and UNINA_SM 1 have NaN thermisation. MetaCheeseDB treats blanks as "not available". The NoThermFac sensitivity (n = 825) removes only "Facoltative". | MINOR | Add to the Table 1 note: "thermization unreported for 26 profiles (13 raw)". |
| m4 | 2 raw-declared profiles silently omitted | DeFilippisF DF_109 (`Pastorino_sardo`) and DF_11 (`Pecorino_La_tentazione_del_frate`) have milk_processing = Raw but a blank pasteurization field, so they fall outside the 954 candidates. | MINOR | Mention them in FS1, or include them with an explicit rule. |
| m5 | Wording for unmatched profiles | FFOOD_301, FFOOD_303 and FFOOD_305 (Parmigiano Reggiano, pasteurization = No) have 712, 3,998 and 2,745 reads (0.11, 0.60 and 0.41 Mb). FFOOD_293 (Taleggio, Facoltative/Pasteurized) has 1,306 reads. All four have cFMD filtered = yes and no column in `CM_UNINA_FFOOD_taxonomic_profiles.tsv` (202 columns). They are the only 4 CM_UNINA_FFOOD cheese records without a profile. The arithmetic (790 + 164 = 954; 954 − 36 − 13 − 3 = 902; 201 − 1 = 200) is correct. | MINOR | Methods L96: "plus 3 CM_UNINA_FFOOD records (FFOOD_301, 303, 305) without a cFMD taxonomic profile (< 4,000 reads; cFMD QC filtered)". Similarly for FFOOD_293. |
| m6 | One strict label to verify | WolfeBE `282_Bethlehem` (Abbey_of_Regina_Laudis) is labelled pasteurized. Bethlehem is generally described as a raw-milk St-Nectaire-type cheese (Marcellino & Benson 1992, cited by Wolfe 2014). Wolfe 2014 Table S1 was not accessible here. | MINOR (verify) | Check Wolfe 2014 Table S1. If it says raw, relabel the profile via an override. |
| m7 | CSV headers and labels | T1:<br>- `BioProject_Accession` holds MG-RAST IDs (mgp3362, mgp14606).<br>- The csv uses "PRJNA1233909\|PRJNA1299487" while the md uses a comma.<br>- Raw_Keys + Past_Keys = 554 ≠ 552 (2 dual-label keys) is undocumented.<br>T2:<br>- `auroc_b`/`auroc_a` are undefined. Code: b = recipe-only `Gauge_Metadata`, a = the fused model.<br>- `model_or_contrast` lists only fused models.<br>- Stale tier names: `Tier1A_All6Mixed_*` (n = 640 = 10 studies), `Tier2B_LeaveLabGroupOut_WithinStudy6Mixed` (n = 902 although within-study AUROC uses the 640 profiles of 10 mixed studies), `Tier2B_LOSO20_*` (22-study LOSO).<br>T3: `n_cal_raw`, `n_cal_past` and `n_test*` are means over 5 seeds (e.g. 72.2).<br>T4: the column is named `species` and the SGB ID present in `phase1_top_sgbs_v3.csv` (`sgb`, e.g. t__SGB7020) was dropped.<br>The supplement has no column dictionary. `IJFM_SUBMISSION_LATEX/supplementary/SUPPLEMENTARY_MATERIAL_IJFM_v7.md` is an older copy: it lacks §3 and has the older Tier 1B and FS1 wording. | MINOR | 1. Rename: `Accession`, `auroc_recipe_baseline`, `auroc_fused_model`, `fused_model`; tiers `..._10Mixed...` and `LOSO22`; `mean_n_cal_raw`, etc.<br>2. Add `sgb_id` to T4.<br>3. Add a data dictionary to the supplement.<br>4. Note dual-label keys in T1.<br>5. Sync the supplement copy. |
| m8 | Tier 3 statement "core-versus-rind transfer shared 10 product keys" | Two more products cross the core/rind split under different keys: the 2 UNINA_SM pecorino wheels (C1) and LeechJ FS00. | MINOR | Write "10 shared keys plus 3 products stored under separate core/rind keys". |
| m9 | Minor source notes | - UNINA_SM_2025 has no row in `cFMD_datasets.tsv` (no reference, accession or MetaRefSGB build); the supplement's "unlisted builds" is consistent with this.<br>- In UNINA_SM_2025, the subtype disagrees with the name for SRR32641869 and SRR32641871 (subtype "Grana", name Parmigiano_Reggiano) and for SRR32641884 and SRR32641859 (subtype "Parmigiano_Reggiano", names Grana_Padano_DOP and Trentingrana). All are raw, so labels are unaffected.<br>- Milk species "Cow" is hard-coded for SantAnna; the BioSample does not give it. Saak 2023 states that the three cheeses "differ with respect to their milk source" (Table S1 is on Dryad, not checked). | MINOR | No change needed beyond a note. |

## 2. Item-by-item results

### 2.1 Metadata columns read by the code (item 1)

- **Data dictionary.** `cFMD_metadata_rules.tsv` defines only the generic cFMD fields. The cheese fields (`Pasteurization`, `Thermisation`, `Milk_processing`, `Technology_of_production`, `Starter_culture`, `Milk_source`, `Part_of_cheese`) come from MetaCheeseDB, whose metadata page is the dictionary.
- **Column-name case.** In 28 files the columns are capitalised; `UNINA_SM_2025` and `YasirM_2023` use lower case. The code's `strip().lower()` unifies them.
- **Overrides.** Added (Gardon, SantAnna) rows take the generic columns from `cFMD_metadata.tsv` and the cheese columns from the override file.

| Column the code reads | Source column, files | Vocabulary (definition) | Observed: all 30 cheese files → strict 902 | Code use | Verdict |
|---|---|---|---|---|---|
| pasteurization | `Pasteurization`/`pasteurization`, 30 `*_additional_cheese_metadata.tsv` | MetaCheeseDB: Facoltative/No/Yes, "explicit pasteurisation status" | No 510, Yes 280, Facoltative 201, NaN 602 → strict No 656, Yes 246 (after overrides) | y_raw = 1 iff "No"; "Facoltative" goes to the probe | Correct. Agrees with `milk_processing` (No↔Raw, Yes↔Pasteurized) for all 790 binary records |
| thermisation | `Thermisation` | Facoltative/No/Yes; "mild heat treatment other than pasteurisation" | No 728, NaN 672, Facoltative 180, Yes 13 → strict No 799, Facoltative 77, NaN 26 | "Yes" excluded (13 = 12 MASTER_WP4_UNINA_2 + 1 WolfeBE, all raw-labelled); "Facoltative" = optional thermisation (77) | Correct; NaN undisclosed (m3) |
| milk_processing | `Milk_processing` | Pasteurized/Raw, "whether milk was processed" | Raw 615, Pasteurized 378 | Used only as the probe's "declared" label (103 Raw / 97 Pasteurized) | Correct; 2 blank-pasteurization Raw records dropped (m4) |
| technology_of_production | `Technology_of_production` (overrides for 4 studies) | Cooked curd / Pasta filata / Semicooked / Uncooked / Uncooked OR Semicooked | Strict: Uncooked 277, NaN 265, Cooked_curd 186, Pasta_filata 96, Semicooked 78; no `Uncooked_OR_Semicooked` | One-hot plus `tech_is_missing` (set before fillna) | Correct |
| starter_culture | `Starter_culture` | NWC/Selected | Strict: NWC 343, Selected 310, NaN 249 | One-hot plus `starter_is_missing` | Correct |
| milk_source | `Milk_source` | Cow/Goat/Mixed/Sheep/Water buffalo/Yak | Strict: Cow 649, Mixed 138, Sheep 54, Goat 51, Water_buffalo 8, Yak 2; no NaN | One-hot | Code correct; value errors (M7); FontanaF "Mixed" is a placeholder for 128 different cheeses |
| part_of_cheese | `Part_of_cheese` | Core / Core AND rind / Rind | Strict: Core 623, Rind 218, Core_AND_rind 61 | One-hot; Tier 3 | Code correct; wording (m2) |
| commercial_name | `commercial_name` (both files) | Free text | 207 strict NaN | prod_key = dataset + name, or sample_id | See M1 |
| dna_extraction_kit | `DNA_extraction_kit` (both) | Rules list of 20 values | 14 strict values plus NaN (CM_UNINA_FFOOD 119); for SaakC the cheese file says `phenol-chloroform method`, while `cFMD_metadata.tsv` says `other` | One-hot (NaN becomes a level) | m1 |
| sequencing_platform | `sequencing_platform` (both) | Rules list | 12 strict values, 6 outside the rules | One-hot | m1 |
| n_of_reads, median_read_len | Same names | `[0-9]+` | 902/902 numeric (reads 0.14-266 M; median 32.4 M) | log1p(reads) scaled, length scaled, 2 flags | Flags always 0 (m1) |
| french_family | Not a cFMD column; override only (GardonH) | PPC/PPNC/PPS/PLCF/PLCL/PMCF/PMCL from ENA titles | 132 GardonH | Carried, not used by any model | Fine |
| filtered | `filtered` (both) | no/yes, "excluded from following analysis" | Strict 19 yes; probe 2 yes | **Not read** | M3 |

**Paper wording versus column meaning.**
- **Correct:** "optional thermization" and "optional heat treatment" (= Facoltative), "raw-labeled sub-pasteurization thermized" (thermisation = Yes) and "103 raw-/97 pasteurized-declared" (= milk_processing).
- **Incorrect:**
  - "PDO" for the whole probe set (M4).
  - "labeled neither or both" (m2).
  - "verified cheese or wheel identifiers" (M1).
  - "two missingness flags", which are degenerate (m1).

### 2.2 Override file (item 2): 238 rows

- **Targets exist.** All 164 `add` rows exist in `cFMD_metadata.tsv`, and all 74 `relabel` rows exist in the cheese metadata. There are no duplicates.
- **Values are valid.** Every value is within the MetaCheeseDB vocabulary.
- **Relabels change only two fields:**
  - pasteurization: 22 rows go Yes → No (FalardeauJ 16, SaakC 6).
  - commercial_name: NaN → cheese names.
  - Technology, starter, milk, part and thermisation are unchanged.
  - The original cFMD value was "Yes" for all 74 rows, which confirms "cFMD labeled all 56/18 records as pasteurized".

| Study | Check against source and paper | Result |
|---|---|---|
| GardonH_2025 (132 added) | ENA PRJEB64630 ("MetaPDOcheese 3: Metagenomic survey of the French PDO cheeses and milks", Genoscope; 146 runs, of which 144 are in cFMD). Sample titles were parsed for treatment, species and family; aliases for part (coeur/surf) and key. | **132/132 match**: label, species (Ewe → Sheep), part, key and family. The 12 exclusions are exactly 2 thermised (ERR12057339 AOP25_D2, ERR12057409 AOP8_A1), 1 unspecified ("PMCL Cheese with Cow milk", ERR12057357) and 9 milk. `label_source` quotes the exact ENA title and submitter ID. Two ENA cheese runs are not in cFMD (ERR12057297, ERR12057358). The preprint abstract confirms "44 French PDO cheeses, 146 metagenomes". Structure: 126 keys = 106 producer groups = 43 PDOs; 6 PDOs have both labels (AOP3, 4, 7, 30, 33, 43). |
| SantAnnaMF_2025 (32 added) | BioSample sample names, SRA library names and the paper abstract | Labels are correct: C and W raw, P pasteurized ("pasteurized and raw milk cheeses from the state of Vermont"). Core/rind is correct. Issues: M2 (SRR30729963 is cheese W; dual extraction) and M3 (15 below QC). "Alpine" is unsupported. Milk species is not in the BioSample. |
| FalardeauJ_2023 (56 relabeled) | NCBI BioSample `milk_treatment` (all 56 fetched) and Falardeau 2023 (PMC10132104) | **56/56 match** (16 Raw: cheeses 8D, 9A, 9B, 9E, all of French origin; 40 Pasteurized, 11 cheeses). BioSample `country_of_origin` is France, Canada or Denmark; `rind_type` is bloomy or washed. The paper reports "43 SRCs produced from raw (n = 12) or pasteurized (n = 31) milk", and the shotgun subset of 15 is consistent with that. The key = cheese (2-4 bio-replicates). The number in the name is the sampling round (2019-09 to 2019-12), not the producer. |
| SaakC_2023 (18 relabeled) | NCBI BioSample `Cheese` (A/B/C), `Batch` = 3, `Week` 1-13, env_medium "cheese rind biofilm"; Saak 2023 (PMC9948695): "pasteurized milk for Cheeses A and B, raw milk for Cheese C" | **18/18 match**; Rind is correct. The 18 profiles are 3 cheeses × 6 weeks of one batch, under 3 keys. The paper says the cheeses "differ with respect to their milk source" (Table S1 not checked; cFMD codes Cow). |

### 2.3 Label-noise audit (item 3): 902 strict + 200 probe profiles

**Method.** I scanned product name, subtype and ENA title or alias. I used raw-only PDO rules (Parmigiano Reggiano, Grana Padano incl. Trentingrana, Comté, Beaufort, Salers, Roquefort, Abondance, Reblochon, Morbier, Brie de Meaux/Melun, Camembert de Normandie, Rocamadour, Picodon, Fontina, Fiore Sardo, Provolone del Monaco, Bitto, Ragusano, Idiazábal, Roncal, La Serena, Emmental Est-Central, Bergkäse, Stichelton) and the keywords latte crudo, lait cru, raw milk and crudo. I also used pasteurized-only rules (Gorgonzola, Stilton, Danablu, Urgèlia, Nata de Cantabria) and the keywords pastorizz and pasteuri.

**Strict cohort.** No profile contradicts these rules. The one possible exception, which needs checking, is m6 (WolfeBE 282_Bethlehem, labelled pasteurized). The single regex hit "Epoisses_de_Bourgogne" was a false positive ("urg").

| sample_id | Study | Set | Label (pasteurization / milk_processing) | Name | Why |
|---|---|---|---|---|---|
| FFOOD_317 | CM_UNINA_FFOOD | probe | Facoltative / Pasteurized | Grana_Padano_DOP_oltre_24_mesi | Raw-only PDO; called raw (p 1.000) (M5) |
| FFOOD_340 | CM_UNINA_FFOOD | probe | Facoltative / Pasteurized | Fontina | Raw-only PDO; called raw (p 1.000) (M5) |
| SRR34820943 | UNINA_SM_2025 | probe | Facoltative / Raw | Wensleydale_Cranberry | Flavoured commercial cheese, normally pasteurized; called pasteurized (M5) |
| FFOOD_398 | CM_UNINA_FFOOD | probe | Facoltative / Raw | Parmigiano_Reggiano | Raw-only PDO; belongs in the strict cohort as raw (also filtered = yes) |
| FFOOD_310 | CM_UNINA_FFOOD | probe | Facoltative / Raw | Grana_Padano_DOP_oltre_24_mesi | Raw-only PDO; strict-raw candidate |
| FFOOD_326 | CM_UNINA_FFOOD | probe | Facoltative / Raw | Fontina_Valdostana | Raw-only; the same name is strict "No" (FFOOD_339) |
| FFOOD_406 | CM_UNINA_FFOOD | probe | Facoltative / Raw | Fiore_Sardo_18_M | Raw-only PDO; 5 strict Fiore Sardo profiles are "No" |
| 282_Bethlehem | WolfeBE_2014 | strict | Yes / Pasteurized | bethlehem / Abbey_of_Regina_Laudis | Usually described as raw milk; to verify (m6) |
| SRR34821078 | UNINA_SM_2025 | probe | Facoltative / Pasteurized | Heumilch_Bergkaese | Bergkäse PDOs are raw-milk, but "Heumilch" is a TSG; uncertain |
| FFOOD_324 | CM_UNINA_FFOOD | probe | Facoltative / Pasteurized | Taleggio_a_pasta_cruda | **Not a contradiction**: "a pasta cruda" means uncooked curd, not raw milk |

**cFMD's pasteurization field is not a consistent product rule.** The same product names carry different statuses (name normalised for age suffixes; counts over strict + probe):

| Product name | Labels seen |
|---|---|
| Taleggio | Yes 8, No 1, Facoltative 1 |
| Asiago | Facoltative 15, No 2, Yes 1 |
| Toma Piemontese | Facoltative 2, Yes 1, No 1 |
| Pecorino Sardo | Facoltative 3, No 2, Yes 1 |
| Montasio | Facoltative 6, No 2 |
| Monte Veronese | No 2, Facoltative 1 |
| Provolone Valpadana | Facoltative 2, No 1 |
| Castelmagno | No 2, Facoltative 1 |
| Valtellina Casera | No 1, Facoltative 1 |
| Water-buffalo mozzarella | Facoltative 68, No 2 |
| Parmigiano Reggiano | No 62, Facoltative 1 |
| Grana Padano | No 41, Facoltative 2 |
| Fontina | No 8, Facoltative 1 |
| Fiore Sardo | No 5, Facoltative 1 |

This supports Limitation 2. It also means the probe is not "PDO permitting either treatment" (M4).

**Unmatched profiles.** FFOOD_301, FFOOD_303, FFOOD_305 and FFOOD_293 are cFMD QC failures with no profile (m5). The paper's arithmetic "954 − 36 − 13 − 3 = 902" and "201 − 1 = 200" is numerically correct, but the stated reason ("identified during metadata and sample screening") is vague.

### 2.4 Product-key granularity and leakage (item 4)

**Sample-ID fallback.** The 207 fallback keys are:
- 198 in single-class studies: FontanaF 128, BertuzziAS 42, PorcellatoD 12, QuigleyL 10, YangC 4, LeechJ 2.
- 9 in WalshAM.

**FontanaF needs no change.** Its 128 profiles are 128 different raw-milk cheeses from different cheesemakers (Fontana 2023: "A total of 128 Italian cheese samples produced from raw milk were collected from different cheese makers").

**Single-class studies whose fallback keys hide replicates:**
- BertuzziAS: 3 trials × 3 treatments × 4 days, plus 6 culture mixes (C3).
- PorcellatoD: 4 replicates × 24 h, 1 month and 3 months.
- LeechJ: the rind and core of one wagashi.

**Mixed studies (Tier 1A per study and the pooled 10-study 5-fold CV).** Fold placement reproduced with `StratifiedGroupKFold`; no model fitting.

| Study | Profiles / keys | Same physical cheese, different keys | Same cheese type, split across folds (Tier 1A) | Test profiles with a same-type, same-label sibling in training (Tier 1A; pooled) |
|---|---|---|---|---|
| GardonH_2025 | 132 / 126 | None proven (14 producers have more than one key) | 32 of 43 PDOs | 117/132; 117/132 |
| CM_UNINA_FFOOD | 119 / 38 | Ripening series (Trentingrana 12-24 M; Caciocavallo 1M/2M; Pecorino Sardo 12/24 M) | 4 of 13 types | 59/119; 59/119 |
| UNINA_SM_2025 | 99 / 78 | **Pecorino_parte_esterna / Pecorino_parte_interna (2 wheels; C1)** | 9 of 60 | 42/99; 35/99 |
| DeFilippisF_xxxx | 51 / 34 | Age variants (Castelmagno/_fresco, Pecorino_Toscano_DOP/_stagionato, Grana Padano ages) | 7 of 24 | 22/51; 22/51 |
| MASTER_WP4_UNINA_1 | 56 / 13 | No | 2 of 10 | 13/56; 13/56 |
| WalshAM_2020 | 55 / 14 | **4 cheeses: CS_32/R32, CS_41/R41, CS_47/R47, CS_42/R42** | 0 in Tier 1A (2 folds) | 0; 10/55 (all 4 pairs split) |
| WolfeBE_2014 | 22 / 21 | Possibly two Tarentaise keys (producer-level keys) | 1 | 2/22; 2/22 |
| FalardeauJ, SaakC, SantAnnaMF | 56/15, 18/3, 32/3 | SantAnna SRR30729963 (M2) | — | 0 |

Pooled 10-study CV total: 258 of 640 (40.3%).

**Measured impact (re-fits of the repo's own primary path):**
- **UNINA_SM_2025, confirmatory Tier 1A** (merge the esterna/interna keys): Δ goes from +0.0570 (p 0.023) to −0.0492 (p 0.651). Merging all 7 Mauriello pecorino profiles into one key gives Δ −0.179, with CLR 0.675. **CRITICAL (C1).**
- **DeFilippisF_xxxx:** with keys = cFMD subtype, Δ goes from −0.041 to +0.024.
- **WolfeBE_2014:** merging the two Tarentaise keys changes Δ from +0.052 to −0.047; using cheese-name keys gives +0.073. With 6 pasteurized keys, this is within partition noise. These shifts do not change the confirmatory conclusions (both remain non-significant).
- **GardonH_2025 (exploratory, PDO grouping):** stack 0.905 → 0.841; Δ unchanged.
- **LGO, LOSO and Tier 1B:** not affected, because whole labs or studies are held out.

**Permutation tests.** These shuffle (key, label) units. Finer keys make the null slightly anti-conservative.

### 2.5 Supplementary CSVs (item 5)

- **T1 values.** Every T1 value matches the source for all 22 rows × 10 columns (Lab_Group, Mixed_Class, N_Samples, N_Product_Keys, Raw/Past samples and keys, Curd_Technologies, Starters). Column sums are 902 / 552 / 656 / 246 / 404 / 150.
- **Supplement descriptions.** The supplement describes T1-T4 only in one-line captions. They agree with the contents: 22 studies, N 902, 552 keys; 202 T2 rows; 36 T3 configurations; T4 = top 25 + *L. rhamnosus*. Header problems are listed in m7.
- **T1 accession column.** Covered in M6. "PRGEB63604" is a typo for PRJEB63604, but that project does not contain the samples; their BioSamples point to PRJEB70611.
- **T2 reproduction.** T2's six confirmatory rows reproduce Table 2, and the Holm adjustment reproduces exactly (0.0012, 0.1170, 0.1272, 0.9191, 1, 1).

## 3. Verified as correct

- **Cohort and exclusions:**
  - 790 cFMD binary + 164 recovered = 954.
  - Pfefer 36.
  - Thermised 13 = 12 MASTER_WP4_UNINA_2 + 1 WolfeBE_2014 (previously "unverifiable" in report A).
  - 3 unmatched; N = 902 (656 / 246); 22 studies; 18 groups as coded; 552 keys; 2 dual-label keys (CM_UNINA_FFOOD Asiago; WolfeBE Jasper_Hill_Farm, a producer covering two cheeses).
- **Probe:** 201 Facoltative → 200 (103 Raw / 97 Pasteurized); DecadtH 19 pasteurized.
- **Override text in Methods:**
  - GardonH: "132 ... excluding 9 milk, 2 thermized, and 1 unspecified". The project is "MetaPDOcheese 3", which resolves report A's unverifiable item.
  - FalardeauJ: "56 ... 16 records (4 cheeses) raw ... 40 (11 cheeses)".
  - SaakC: "Cheese C (6) raw, A and B (12) pasteurized".
- **MetaRefSGB builds:** Mar22 12 studies / 309; Jan25 6 / 329; unlisted 264 (GardonH, SantAnnaMF and YasirM are listed as "*"; UNINA_SM_2025 is absent).
- **Table 1 curd technology and starters,** and milk species apart from M7.
- **Code interpretation:**
  - y_raw = (pasteurization == "No").
  - "Facoltative" = optional per production specification (MetaCheeseDB).
  - thermisation == "Yes" excluded.
  - Missingness flags set before fillna.
  - Every column read exists after `lower()/strip()`.
- **No duplicates:** no duplicate run or experiment accessions and no identical SGB profiles across the 1,102 strict + probe profiles. One duplicate BioSample (SantAnna, M2). The CM_UNINA_FFOOD and DeFilippisF re-submissions in PRJNA1299487 and PRJNA1233909 (same aliases, new runs) are not used by UNINA_SM_2025.

## 4. Reproducibility

All scripts are in `/tmp/claude-0/s/062788710400/scratchpad/audit_G/`:

| Scripts | Purpose |
|---|---|
| a05 | Cohort rebuild |
| a06 | Match to OOF |
| a07-a09 | Vocabularies |
| a12 | Duplicates |
| a15, a18, a19 | GardonH, FalardeauJ and SantAnnaMF vs ENA/BioSample |
| a16, a21 | Fold placement |
| a20, a26 | ENA titles; label rules |
| a22 | T1 |
| a24 | Unmatched profiles |
| a25 | OOF subsets |
| a27 | Overrides |
| a29-a32 | Tier 1A re-fits |
| a33 | Conformal splits |
| a34-a35 | Lab-group re-fits |

ENA/NCBI downloads are in `audit_G/ena/` and `audit_G/*.xml`.
