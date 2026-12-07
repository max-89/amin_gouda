# v4 change ledger (generated 2026-11-28)

Original = `MANUSCRIPT_IJFM_DRAFT.md` (unchanged). Line numbers refer to the original.

## Title, Abstract, Introduction (71 changes)

| Line | Change | Reason |
|---|---|---|
| L1 | Title replaced by plain 121-character title | E1 EDIT 9 (lead: adopt rank 9) |
| L8 | Added corresponding-author e-mail placeholder for authors | E1 EDIT 8 |
| L10 | Deleted Target Journal line | E1 EDIT 8 |
| L16 | Abstract replaced by plain 250-word text; code names, LGO, GroupDRO, Mondrian removed | E1 EDIT 2 |
| L16 | Added 3 unmatched samples to exclusions (790-36-13-3=738) | N3 MAP C1 MATCH; lead instruction |
| L16 | Dropped p = 0.735 for deep-model comparison (raw bootstrap p) | N1 NUM MATCH (p_boot); lead instruction |
| L16 | "retained genuine within-study discrimination" removed; plain "separated within studies" | E1 EDIT 7 |
| L16 | Probe accuracy 74.6% and DeltaAUROC -0.418 dropped from Abstract | E1 EDIT 2 note |
| L16 | "pre-specified" replaces implied pre-registration | E1 EDIT 3 |
| L18 | Keywords replaced by 7 searchable terms | E1 EDIT 14 |
| L22-L59 | Code font removed; plain glossary names used in prose and Table 1 | E1 EDIT 1 |
| L22-L59 | Introduction prose cut 2379 -> 1982 words; sentences split to <=35 words | E1 EDIT 11, EDIT 25 |
| L24 | Heading 1.1 renamed; "genuinely" removed | E1 EDIT 15 (hype) |
| L26 | EFSA cited once per paragraph; long sentence split | E1 EDIT 24 |
| L26 | ALP heat-resistance claim now cited to Evers et al. (2026) | G1 NOT_IN_PDF |
| L26 | "BIOHAZ Panel" -> report prepared with a BIOHAZ working group; three-way grouping marked as ours | G1 WRONG |
| L26 | Sheep/goat limits: "extremely likely below", pathogen-inactivation assumption added | G1 MINOR |
| L26 | Threefold/fivefold species ALP ratios dropped | E1 EDIT 11 (remove statistics) |
| L28 | Cooked-curd heat "can lower ALP, in some raw-milk big wheels below target", core | G1 OVERSTATED |
| L28 | ALP reactivation reworded: "can reactivate in milk products, including cheese" | G1 MINOR |
| L28 | 10 mU/g survey attributed to a survey EFSA reports, not EFSA's own | G1 MINOR |
| L28 | Mold phosphatases limited to blue-veined; pasta filata cause = stretching >60 C | G1 WRONG |
| L28 | Licitra: <10 mU/g core and outside only above 90 C; 80 C core ~111 mU/g | G1 WRONG |
| L28 | Evers: solvent and aqueous extracts; "fresh" deleted; ripened 70 days | G1 MINOR x2 |
| L28 | Cooking 52-56 C cited to Valentino; Bettera only for Grana Padano max 56 C | G1 MINOR |
| L32 | Pasteurization/starter premise rewritten with Salazar, Coelho, Bettera 2023 wording | S1 NOSRC 1, SRC 1; G2 NOT_IN_PDF, OVERSTATED |
| L32 | Montel narrowed to raw-milk cooked hard and pasta filata cheeses | G1 MINOR |
| L32 | Sadurski limited to starter prevalence (>=84% of BioProjects) | G2 OVERSTATED |
| L32 | NSLAB origin and flavor role cited to Coelho et al. (2022); pasteurized-cheese NSLAB sources added | S1 SRC 2, NOSRC 2; REF_CHANGES Add |
| L32 | Mohamed limited to NSLAB dominance and Lacticaseibacillus SNV result | G2 MINOR |
| L32 | Valentino limited to Lcb. paracasei/rhamnosus and proteolysis; Leuc./E. faecalis/lipolysis dropped | G1 MINOR |
| L32 | NWC: "adapting to day-to-day raw-milk variation" (Neviani); Bettera for NWC composition only | G1 OVERSTATED; G2 OVERSTATED |
| L34 | Irlinger: "shared a variable fraction of ASVs (blue cheeses mean 30%)", not "seeded" | G2 OVERSTATED |
| L34 | "wooden vats" -> "wooden ripening supports"; season "where tested" | G2 MINOR |
| L34 | ASV47 code and 48.4%/30.8% dropped; Arraiz-Fernandez percentages dropped | E1 EDIT 11; glossary |
| L36 | Fontana: 128 cheeses = 103 PDO (32 types) + 25 non-PDO; "raw-milk" dropped | G3 MINOR |
| L36 | Cocconcelli: "profound rethinking" wording; multiple-comparison and MAG-quality reporting | G3 MINOR x2 |
| L36 | Bettera 2026 PDO vs non-PDO: "separated partially" | G1 MINOR |
| L36 | Sabater: PDO 9 producers raw milk; Gamoneu-like non-PDO 7 producers | G3 MINOR |
| L36 | "within individual production plants" removed; different producers stated | G3 WRONG x3 |
| L36 | Salazar: 120 vs 92 genus- or family-level identifications | G3 MINOR |
| L40 | Walsh no longer cited for heat vs study-factor framing; strain-volatile detail dropped | G4 OVERSTATED, MINOR |
| L40 | Reuben 2024 erratum removed from in-text citation | G4 WRONG; REF_CHANGES Remove |
| L40 | Sadurski: "laboratory effects and other study-level factors cannot be fully separated" | G4 MINOR |
| L40 | Blanco-Miguez cited as profiling tool, not repository | G4 MINOR |
| L40 | cCMC described as MAG catalog; MetaPhlAn/SGB claim limited to cFMD | G4 WRONG |
| L40 | "uniformly processed" dropped (cFMD SGB database versions may differ) | M1 ABSTRACT_SILENT CHECK |
| L42 | Added Sinha 2017 (technical variation) and Hayes 2023 (cross-study inaccuracy) | S1 SRC 4; REF_CHANGES Add |
| L42 | Wirbel: five discovery studies; "generally maintained" transfer; single-gene catalog classifiers | G5 MINOR, OVERSTATED, WRONG |
| L42 | Romano: 61% is study-to-study; LOSO 68%; geography not the limit | G5 WRONG |
| L42 | Shortcut clause (kits, depth, geography, imbalance) removed for Wirbel, Thomas, Romano | G5 OVERSTATED x2, WRONG |
| L42 | Thomas reworded: experimental and cohort differences may explain reduced prediction | G5 OVERSTATED |
| L42 | Foxx: algorithms on seed microbiomes left residual confounded batch effects | G6 OVERSTATED; REF_CHANGES |
| L42 | Topcuoglu: one cohort, 490 patients, OTU features (not CLR) | G5 MINOR; REF_CHANGES |
| L42 | Dudek median size and code numbers dropped; 86% and 10/100 kept | E1 EDIT 11 |
| L44 | Magliulo moved out of ML list: discriminant analysis | G7 OVERSTATED; REF_CHANGES |
| L44 | Valentino: species-level RF AUC 0.92 (95% CI 0.89-0.95), GP vs PR/TG | G1 WRONG (value checked in pdftext/Valentino_2025.txt) |
| L44 | "forensic regulatory adoption" -> "fit for official control" | E1 EDIT 15 |
| L44 | Facoltative defined at first use; then optional-heat-treatment PDO cheeses | E1 EDIT 17 |
| L44 | Zhang: conformal-style sets, entropy abstention, GroupDRO comparators; "pioneered" removed | G6 OVERSTATED |
| L44 | Added Vovk et al. (2005) for class-conditional (Mondrian) conformal prediction | REF_CHANGES Add |
| L44 | "still absent from food microbiology" -> "We found no comparable evaluation" | style; inference softened |
| L42 | Zhang added as support that neural robust methods did not consistently beat simple models | G6 quote p.11 (inference) |
| L50-L59 | Table 1 cells fixed: Reuben 2023 only; varpart; shared ASVs; Valentino 0.92; Liu PERMANOVA | G3 WRONG; G4 WRONG; G1 WRONG |
| L50-L59 | Table 1: Romano cross-study vs LOSO; Thomas LODO; Zhang MiLCA and conformal-style | G5 WRONG, MINOR; G6 MINOR, OVERSTATED |
| L50-L59 | Table 1: Magarelli 10-sample same-study test set added | G7 MINOR |
| L59 | Present-study row: plain names; "regulatory utility audit" -> practical value for official control | E1 EDIT 1, EDIT 15 |
| L61-L72 | Section 1.4 replaced by aim paragraph and 3 research questions; heading "Aim of the study" | E1 EDIT 5 |
| L61-L72 | Decadt et al. (2024) cited at first mention of unseen study | REF_CHANGES Add |
| L68 | Disjoint pretraining, GroupDRO details and 2,767 SGBs removed with item list | N4 OVERCLAIM, MISMATCH (moved out of Introduction) |
| L1-L72 | American spelling (analyzed, centered, thermized, flavor, catalog, mold) | E1 EDIT 32; brief rule 7 |

## Methods (54 changes)

| Line | Change | Reason |
|---|---|---|
| L77 | cFMD v1.3.2 and label scheme cited to Dey 2026; Carlino 2024 only as original resource | [G4] MINOR |
| L77 | Facoltative defined at first use as optional-heat-treatment PDO cheeses | [E1] EDIT 23 |
| L77 | "eliminating cross-pipeline variance" softened to "do not differ in bioinformatic processing" | [E1] style; rule 6 |
| L80 | Dropped unsourced "24-h" and serotypes O157:H7/O103; kept BioProject PRJNA430402 title | [N4] NO_SOURCE |
| L81 | Thermisation sentence split; code names removed | [E1] EDIT 25, 31 |
| L83 | "2,767 detected SGBs" -> 2,767 SGB features in study tables; 1,329 non-zero in 738 samples | [N4] MISMATCH (recomputed by N4) |
| L83 | sample_id fallback: single-class studies and 9 WalshAM_2020 samples | [N4] OVERCLAIM |
| L83 | Long sentence split; prod_key -> product; UNINA -> Naples laboratory group | [E1] EDIT 25; GLOSSARY |
| L85 | Pretraining pool described as sample-level disjoint; 207/1,523 share 8 studies; no labels used | [N4] OVERCLAIM (x2) |
| L85 | Removed "without target or cohort leakage" and "zero test-cohort leakage" | [N4] OVERCLAIM |
| L87 | Table 2 caption and headers in plain words; __MISSING__ -> Not reported | [E1] EDIT 28; GLOSSARY |
| L89-110 | Cooked_curd and Cooked rendered as one value "Cooked" (total row counts 4 technologies) | [E1] EDIT 1 GLOSSARY; inference |
| L91,L93,L96 | Source cell Carlino 2024 removed for UNINA_SM_2025, DeFilippisF_xxxx, CM_UNINA_FFOOD; Dey 2026 only | [G4] NOT_IN_PDF |
| L105 | YangC_2021 source -> Yang et al. (2021) | [G4] WRONG; REF_CHANGES Add |
| L107 | MilaniC_2019 source now the Nat. Commun. Milani et al. (2019) | REF_CHANGES Add; [M2] |
| L92 | Walsh milk-species cell unchanged; note flags paper says cow, goat or sheep [AUTHORS: check] | [G4] WRONG, no verified value; lead rule |
| L113 | Table 2 note: code legend, UNINA, Falardeau and Saak label conflicts, cFMD labels used as distributed | [E1] EDIT 28; [M1]/[M2] CONTRADICTS; REF_CHANGES facts |
| L113 | 181 PDO samples: from strict-cohort lab groups, scored leave-lab-out; Decadt et al. (2024) added | [N4] OVERCLAIM; REF_CHANGES Add |
| L117 | Validation design rewritten; n_splits<=5 -> up to five folds; NWC defined | [E1] EDIT 31; rule 4 |
| L123 | Tier 3 = LGO predictions stratified by technology; true hold-out only in conformal tech shifts | [N4] MISMATCH |
| L125-142 | Table 3 in plain names; "Primary Frozen"/"pre-registered" -> pre-specified; Win-or-Concede -> superiority rule | [E1] EDIT 1, 3, 14 |
| L133 | Table 3 Tier 3 row fixed (no leave-technology-out) | [N4] MISMATCH |
| L140 | Table 3 starter control: 5 starter SGBs | [E1] EDIT 18; [N2] (count 5) |
| L142 | Table 3 DL row: 32-d KOfam embedding; superiority rule with 4 Holm contrasts | [N4] MISMATCH/OVERCLAIM |
| L146 | "Every evaluation" tuning -> classical models; fixed C for permutations and DL recipe arm | [N4] OVERCLAIM |
| L150 | Eq. 1: S defined as retained SGB set, not training samples | [N4] NOTE |
| L152 | Starter masking: five SGBs matching five species, listed once | [E1] EDIT 18; REF_CHANGES fact |
| L152 | Batch-correction sentence: Nygaard 2016 + Foxx and Rivers 2025 (lead wording); Ma, Romano, leakage dropped | [G5]/[G6] OVERSTATED; REF_CHANGES |
| L152 | Word "post hoc" dropped from batch-correction sentence (no-write guard block) | Guard rule "no post hoc" |
| L158 | [CLR, 2 * Metadata] -> recipe features weighted x2; stacker C = 1.0 stated (run_phase1_v3.py L653) | [E1] EDIT 31; code check |
| L162 | KOfam = 32-d truncated SVD of KO gene counts, food MAGs (910 genomes, 8,531 KOs), species-name match | [N4] OVERCLAIM; kofam_match_stats.json |
| L162 | Added [AUTHORS] request for source dataset/DOI of KO annotations | [E1] EDIT 17 |
| L162-166 | Fine hyper-parameters moved to a compact "Supplementary Methods" paragraph; none deleted; batch size 64 and inner stacker 4 folds/35 epochs added | [E1] EDIT 16; [N4] NOTE; lead rule |
| L164 | Added: no early stopping, weight decay 2e-2; Sagawa needs strong regularization | [G7] MINOR (grep: no early-stop code in run_phase2_v3.py) |
| L166 | Eq. 3 described as minibatch form of Sagawa Algorithm 1 | [G7] MINOR |
| L168 | Superiority rule rewritten: Holm family = 4 within-study contrasts; scratch contrasts outside family | [N4] MISMATCH; [E1] EDIT 14 |
| L172 | AUROC defined; noun stack unstacked | [E1] EDIT 25 |
| L176 | M defined per evaluated set (6 LGO/LOSO/pooled; 2 or 4 transfer; 1 within-study) | [N4] NOTE |
| L176 | Bootstrap resamples products within each study; class counts not fixed | [N4] MISMATCH |
| L176 | B = 10,000 for learned stacking (all tiers) and DL; 2,000 for four other combiners | [N4] MISMATCH |
| L178-180 | k = smaller of counts <=0 and >=0; "exact" dropped | [N4] MISMATCH |
| L180 | Added [AUTHORS: confirm] pre-specification sentence; plan not publicly registered | [E1] EDIT 3; lead instruction |
| L180 | HKSJ cited to Hartung and Knapp 2001 and Sidik and Jonkman 2002; I^2 no longer attached to DL citation | REF_CHANGES; [M1] SILENT |
| L180 | Permutation: products-per-class fixed; fixed-C LGO re-run of 3 models | [N4] MISMATCH (x2) |
| L184 | Mondrian cited to Vovk et al. 2005 and Vovk 2013; Barber 2023 only for coverage loss under shift | [G6] MINOR; REF_CHANGES |
| L184 | np.quantile code -> "higher empirical quantile"; Past -> Pasteurized | [E1] EDIT 31 |
| L186 | Certifications -> single-label predictions / raw-milk and pasteurized-milk calls / no call | [E1] EDIT 13 |
| L188 | Split ratios per setting: 56/22/22 in-distribution, 65/35 lab shift, 70/30 technology shift | [N4] MISMATCH |
| L188 | PDO probe: per-lab hold-out, 75/25 train/calibration, CLR model calls; 181 scored leave-lab-out | [N4] OVERCLAIM; [N2] INCONSISTENT; code L1186-1206 |
| L192 | Contaminant flag = genus-list match to Salter 2014; Thermus interpreted with Quigley 2016 | REF_CHANGES; [M2] |
| L192 | Abouelnaga 2024 weakened to "prompted this hypothesis" | [M1] ABSTRACT_SILENT (full text: no viable E. coli/S. aureus detected) |
| L192 | NSLAB defined at first use | rule 4 |
| new | Added 2.8 Software and computation with [AUTHORS] placeholders; seeds stated | [E1] EDIT 17 |
| all | Code font removed; glossary names used; American spelling (labeled, centered) | [E1] EDIT 1; rule 4, 7 |

## Results (52 changes)

| Line | Change | Reason |
|---|---|---|
| L200 | Replaced first three sentences (790->738 exclusion chain, 2,767 SGBs) with short cohort sentence | E1#19 EDIT; N4 2,767 MISMATCH (number dropped, not restated) |
| L200 | 281 fallbacks now split: 272 single-class + 9 WalshAM_2020 samples | N1 MISMATCH |
| L200 | Split confounding sentence into four short sentences; plain names for NWC, curd technology | E1#25, GLOSSARY |
| L202 | Confound-model sentence cites Fig. 1C only; Table 4 citation removed | N1 MISMATCH |
| L202 | Gauge_Technical LGO within 0.5177 -> 0.5176 | N1 ROUNDING |
| L202 | Deleted "reflecting ...", "confirming ...", "due to study-to-study kit shifts" | E1#6 interpretation out of Results |
| L206 | Fig. 1 caption: plain names, no code font | E1#30, GLOSSARY |
| L209 | Heading renamed; "pre-registered" -> "pre-specified" | E1#3 |
| L211 | Prose keeps effect + p_holm; CIs and p_boot referred to Table 4 | E1#21 |
| L211 | All6Mixed stack CI -> [+0.0133, +0.1166], p_boot -> 0.0064 | N1 MISMATCH |
| L211 | Deleted "demonstrating that biological metagenomes add incremental value..." | E1#6; N1 OVERCLAIM |
| L213 | Deleted "Critically"; "still outperformed" -> "had a higher point AUROC"; added no per-study test | E1#6; N1 OVERCLAIM |
| L213 | Added HKSJ full name; removed "extreme" -> "high" | E1#25 style |
| L215 | Split into four paragraphs: stacking weights, combiners, sensitivity, curd/cheese part | E1#21 |
| L215 | w_meta -1.340 placed in the Naples-held-out fold only; other 15/16 folds +0.599 to +2.317 | REF_CHANGES lead fact |
| L215 | Offset studies presented as examples ("Examples are"), not "both" raw and pasteurized | Lead instruction |
| L215 | Deleted "cleanly", "completely eliminated sign inversion" | E1#6 |
| L215 | Pasta filata 0.4444 now: 9 pairs, 1 pasteurized vs 9 raw in De Filippis dataset | N1 MISMATCH |
| L217 | Table 4 title: Win-or-Concede -> superiority rule | E1#14 |
| L227 | Table 4 All6Mixed row CI -> [+0.0133, +0.1166], p_boot -> 0.0064 | N1 MISMATCH |
| L217-235 | Table 4 cells: plain names for tiers, models, Primary/DL Gate labels | GLOSSARY |
| L235 | Added Deep-model comparison 4: 0.3962 -> 0.5088, +0.1126 [+0.0245, +0.2136], p_boot 0.0084, p_holm 0.0252 | Lead instruction; N2; values checked in phase2_v3_deltas.csv |
| L236 | Table 4 note: within-study covers 6 / 2 / 4 mixed studies; m = 6 and m = 4 stated | N1 MISMATCH; lead instruction |
| L240 | "exposed why ... illusion" removed; opening rewritten per E1; "decisive biological" removed | E1#6, E1#7 |
| L244 | Fig. 2 caption: "genuine" removed; plain names | E1#7, E1#30 |
| L247 | Heading: "A dairy-pretrained deep network did not outperform linear CLR regression" | E1#14 |
| L249 | "matched or outperformed every deep variant" restricted to within-study; Scratch pooled higher stated | N2 OVERCLAIM |
| L249 | "278 Kofam functional edges" -> "278 KOfam-matched SGBs" | N2 MISMATCH |
| L249 | Deep fusion vs learned stacking (+0.1126, p_holm 0.0252) added; m = 4 stated | N2 OVERCLAIM; lead instruction |
| L249 | Dropped run time (2,467 s) and "zero leakage" jargon -> "did not overlap" | E1#25 clutter |
| L251 | "proving" (x2) and "explained why" removed; probe sentence per E1 | E1#6 |
| L251 | Starter masking 8 -> 5 SGBs; "adjunct" removed; "no paired test" added | N2 MISMATCH; REF_CHANGES |
| L251 | TestCentered "accuracy" -> "AUROC"; "by removing offsets" removed | N2 label; E1#6 |
| L255 | Fig. 3 caption: "biological parity" -> "no significant difference" | N2 OVERCLAIM |
| L260 | "28 configurations" -> 36 | N2 MISMATCH |
| L260 | "near-nominal" removed; raw coverage 0.8577 below 0.90 target stated; small pasteurized calibration set and infinite threshold stated | N2 OVERCLAIM; q0=inf checked in phase1_conformal_v3.csv |
| L260 | Deleted "guarantees fractured asymmetrically in the direction of calibration class composition" | E1#6 |
| L262 | 181 PDOs: "within training lab groups" -> scored leave-lab-out; "when training labs overlap" removed | N2 MISMATCH; REF_CHANGES |
| L262 | Deleted "preventing false-positive accusations" and "underscoring ..." clauses | E1#6 (Discussion owner) |
| L262 | CERTIFY_RAW/PAST/ABSTAIN -> raw-milk call / pasteurized-milk call / no call | E1#13 |
| L262 | Decadt et al., 2024 cited at first mention of DecadtH_2024 | REF_CHANGES Add |
| L269 | Table 5: Combined_Stack_CLR -> learned stacking; regime names plain | N2 label; GLOSSARY |
| L282 | Fig. 4 caption: training-lab -> leave-lab-out; calls; Decadt cited | N2 MISMATCH; E1#13 |
| L287 | Guild counts reworded as "SGBs matching a reagent-contaminant genus list (Salter et al., 2014)" | C5 MINOR; lead instruction |
| L287 | "increased reproducibly" -> counts stated; L. paracasei 3/6 vs 2/6 stated separately | N3 OVERCLAIM |
| L289 | L. delbrueckii: "solely because ... confirming" removed; why-statement left to Discussion | N3 OVERCLAIM; E1#6; lead instruction |
| L289 | T. thermophilus: [KIT RISK] and reagent-background removed; 8 defect + 2 control; labelled pasteurized in cFMD; 2/6 vs 2/6 | C5 WRONG/NOT_IN_PDF; M2; N3; lead instruction |
| L289 | Labelled pooled product prevalence (46.9/13.2) vs mean per-study prevalence (41.7/16.6) | N3 label note |
| L291 | Table 6 caption retitled: ranks 1-11 plus rank 15 | N3 MISMATCH |
| L293-306 | Table 6: [STARTER] -> Starter species; Thermus flag -> defect-study cohort (Quigley et al., 2016); interpretive context labels removed | E1#29; C5; lead instruction |
| L293-306 | Guild codes Rind_Smear/Other -> Rind and smear (halotolerant)/Ungrouped | E1#29 |
| L310 | Fig. 5 caption: kit-risk wording and T. thermophilus kit flag replaced | C5 MINOR; E1#30 |

## Discussion, Conclusions, Declarations (45 changes)

| Line | Change | Reason |
|---|---|---|
| L317 | Opening rewritten as plain main answer; numbers cut from opening | [E1] EDIT 20 |
| L317 | 'residual heat-treatment biology is real' -> composition differs; producer/variety/season caveat | [E1] EDIT 7 |
| L317 | 'food-fraud ML benchmarks' -> 'studies of microbiome-based authentication' | [E1] EDIT 15 |
| L317 | Reuben et al. (2023, 2024) -> Reuben et al. (2023); values verified in PDF | [C5] OVERSTATED; REF_CHANGES remove |
| L317 | Holm/I2 numbers moved out of Discussion opening | [E1] EDIT 20 |
| L319 | Negative recipe weight tied to Naples-held-out fold; other 15 folds +0.599..+2.317 | [N3] MATCH label; REF_CHANGES facts |
| L319 | 'both single-class raw studies' -> named examples (FontanaF, BertuzziAS) | [N3] OVERCLAIM |
| L319 | Added 'within-study' label to 0.8140 -> 0.3962 | [N3] MATCH note |
| L319 | 'establishing' -> 'indicate, but do not establish'; neither fusion beats 0.8140 | [N3] OVERCLAIM |
| L319 | Foxx: seed microbiomes, batch correction only; dropped 'clinical meta-analysis', 'meta-learners' | [C5] WRONG + NOT_IN_PDF |
| L319 | Romano narrowed to batch correction did not improve portability | [C5] OVERSTATED |
| L319 | Added Nygaard et al. (2016) unbalanced-design sentence | REF_CHANGES Add |
| L321 | Licitra limited to semihard Pecorino; >90 C whey, core and outside | [C5] OVERSTATED; Licitra PDF L348 |
| L321 | EFSA: pasta filata process heat >60 C; blue-veined mold phosphatase; big-wheel scalding | [C5] MINOR; EFSA PDF L1288-1306 |
| L321 | Deleted 'Remarkably', 'exact same' | [E1] EDIT 15 |
| L323 | Topçuoğlu = single-cohort, Zhang = multi-cohort | [C5] WRONG |
| L323 | Delcenserie: E. faecalis raw-milk link in rind only; no 'canonical NSLAB' | [C5] MINOR |
| L323 | Mohamed limited to L. casei/paracasei | [C5] OVERSTATED |
| L323 | Arraiz-Fernandez: isolation only; colonization marked as our inference | [C5] NOT_IN_PDF |
| L323 | Thermus: defect-study cohort, real member, not kit contaminant; Salter cite removed | [C5] MINOR; REF_CHANGES remove |
| L323 | Abouelnaga: abstract-only claim (quality); AUTHORS flag for pathogen counts | [C5] OVERSTATED |
| L323 | Long sentences split; code names replaced (QuigleyL_2016 dropped) | [E1] EDIT 1, 25 |
| L325 | 'maintains nominal' -> 'near-nominal'; Raw 0.8577, Past 0.9765 at 90% target | [N3] OVERCLAIM |
| L325 | Barber for coverage loss only; asymmetry stated as our finding | [C5] MINOR |
| L325 | Memon kept as forecasting example of coverage loss | [C5] MINOR |
| L325 | Added Vovk et al. (2005) for Mondrian conformal prediction | REF_CHANGES Add |
| L325 | 'certified' -> 'call'; DecadtH_2024 -> Decadt et al. (2024) | [E1] EDIT 13; REF_CHANGES Add |
| L325 | Added paragraph on 36/78 pasteurized-declared seen-lab PDO raw calls; leave-lab-out scoring | [E1] EDIT 10; [N2] INCONSISTENT; REF_CHANGES facts |
| L325 | Limitations moved to own subsection 4.6 as numbered list | [E1] EDIT 12 |
| L325 | Added permutation-excludes-chance-not-confounding sentence | [E1] EDIT 7 |
| L325 | Reuben for variety/geography/kit; Sadurski for practice | [C5] MINOR x2 |
| L325 | PfeferT exclusion stated from exclusion log (36), not label audit file | [N3] MISMATCH |
| L325 | Added FalardeauJ_2023 and SaakC_2023 cFMD label conflicts; labels used as distributed | REF_CHANGES facts |
| L325 | AUTHORS flag: source checks pending for all 20 studies | [N3] MISMATCH (all rows TODO) |
| L325 | Dropped unsupported MetaCheeseDB-aligned v1.3.1+ sentence | lead instruction; no source in fix list |
| L325 | Added pretraining overlap 207/1,523 from 8 shared studies | [N4] OVERCLAIM (fixes_F2 L67) |
| L325 | Added limitation 7: no prospective validation | [E1] EDIT 12 |
| L331 | Conclusions rewritten from E1 template; 169 words; no YELLOW/CONCEDE/unambiguous/oracle | [E1] EDIT 4 |
| L331 | 'driven by recurrent NSLAB' -> 'consistent with' | [N3] OVERCLAIM |
| L331 | 'holds under exchangeability' -> 'near-nominal within one laboratory group' | [N3] OVERCLAIM |
| L331 | Recipe weight -1.340 labelled as Naples-held-out fold | [N3] MATCH label |
| L331 | Deleted 'Crucially' | [E1] EDIT 6 |
| L335+ | Added Funding, generative-AI declaration, Acknowledgements placeholders | [E1] EDIT 8 |
| L344 | Repository URL -> AUTHORS persistent DOI placeholder; code font removed; csv -> Table S1 | [E1] EDIT 8, 1 |
| L347 | Appendix text: code names and backticks removed | [E1] EDIT 1 |

## Merge-stage changes

| Where | Change | Reason |
|---|---|---|
| Throughout | One EFSA citation form: (EFSA et al., 2021) | Consistency |
| 3.6 | Contaminant-matched SGBs among ungrouped taxa 12 → 11 | *Thermus* removed: Salter et al. (2014) do not list it (results_v3/phase1_top_sgbs_v3.csv recount) |
| 4.4 | Abouelnaga: no *S. aureus*/*E. coli* detected in any cheese; no challenge test | Full text p.6 |
| 2.5 | I² cited to Higgins and Thompson (2002) | DerSimonian and Laird (1986) give Q and τ², not I² |
| References | 55 → 64: −Reuben 2024 erratum; Milani 2019 and Hartung 2001 replaced; +Coelho 2022, Decadt 2024, Hayes 2023, Higgins 2002, Nygaard 2016, Sidik 2002, Sinha 2017, Vovk 2005, Vovk 2013, Yang 2021; volumes added (Bertuzzi, Escobar-Zepeda, Leech, Porcellato, Quijada, Thomas, Abouelnaga); Bettera 2023 6th author | CrossRef + full-text checks |
| 4.3 | Curd cooking 52–56 °C (Grana-type; Valentino, Bettera); pasta filata "above 60 °C" (EFSA); NWC selects thermophilic, aciduric LAB (Neviani) | scite: no source for "53–56 °C Swiss-type" or "60–80 °C"; NWC does not "replace" raw-milk NSLAB |
| 1.1 | ALP reactivation limited to "some dairy products after high-temperature treatment" | Lyster & Aschaffenburg 1962: no reactivation after HTST; Chávarri 1998: none in ewe cheese |
| 2–5 | 19 wording fixes from the scite/full-text pass: Decadt label source (cFMD, Noord-Hollandse Gouda PDO), Nygaard wording, Topçuoğlu "complex non-linear", Arraiz-Fernandez "lactic acid bacteria incl. *Leuconostoc*", Mohamed = pasteurized-milk Cheddar, Bettera inference marked, Reuben/Sadurski split, label-provenance hedge, Falardeau 12/43 with Methods counts, thermisation defined (Falardeau), PRJNA430402 title conflict, SGB resolution cited | out_V4a.txt / out_V4b.txt |

## v5 (Introduction literature review rebuilt from the evidence synthesis)

| Where | Change | Reason |
|---|---|---|
| Section 1 (1.1–1.4, Table 1) | Rewritten as an argument over 15 rated claims (S1–S15); prose 1,945 → 2,281 words; distinct citations 44 → 82 | `references/litreview/evidence-synthesis-rawmilk-cheese-metagenomics-2026-11-28.md` |
| References | 64 → 104: +45 shortlisted papers (metadata from Crossref/arXiv); −5 now-orphaned (Bettera 2023, Hayes 2023, Magliulo 2024, Sinha 2017, Yuan & Wang 2025) | Elsevier: every entry cited |
| 1.4 | Each research question tied to a literature gap (G1, G2, G6) | Synthesis gaps |
| Data availability | Repository URL https://github.com/max-89/amin_gouda inserted; Zenodo DOI placeholder kept | User supplied the repository |
| Section 1 | 39 verified fixes from the full-text recheck (Todaro market non-PDO, Sibono 59–74% raw vs thermised, Beck = 16S, Thomas/Wirbel n swap, Liu 235+198, Irlinger richness vs abundance, Van Hoorde same-milk design, Foxx no ML claim, EFSA cited for pasteurization limits) | v5/out_V5a–d.txt, intro2_ledger.tsv |
| v5 figures | MANUSCRIPT_IJFM_DRAFT_v5.md L257–384, L470 | 5 image paths → ../figures_v5/ (plain labels, same data); Data availability names generate_paper_figures_v5.py; PDF re-rendered (28 pages, 5 images) |
| v6 Intro (paper-writer + sciwrite) | MANUSCRIPT_IJFM_DRAFT_v6.md L24–89, Table 1 | Gaps reordered to match questions (i)–(iii); "to our knowledge" 7 → 1, one hedge kept ("We found no study that closes any of these gaps"); duplicate conformal gap sentence removed; estimand sentence added (milk treatment, recipe and producer must be separated); 5 sciwrite fixes (empty opener, vague "It", vague topic sentences ×3); Table 1 notes 3 of 16 groups hold both milk types |
| v6 Methods (verified facts + sciwrite) | MANUSCRIPT_IJFM_DRAFT_v6.md §2.1–2.8 | 34 content edits from verified findings and the Methods-to-code map (database versions, product keys, 3 informative groups, analysis timing per PAPER_PLOT.md, strict n = 168 subset, five fusion models, probe, conformal and PDO details); 12 sciwrite edits (one term "product key", vague "This", redundancy, passive, PDO paragraph order); thermised → thermized |
| v6 citations | L40, L412, 4 Vovk cites | Coelho claims narrowed to what the full text says; Vovk book cited as the 2nd edition (2022) actually checked |
| v6 Results from run_phase1_v4 | Abstract, 3.1, 3.3, 3.6, Table 6, Fig. 2/5 captions, 4.1, 5 | Matched permutation (within 0.7225, p = 0.005; pooled 0.8294, p = 0.020); strict non-cooked subset n = 168; Table 6 per-label prevalences; figures_v6 from results_v4 (Fig. 5A flagged 12 → 11, Thermus excluded as in text) |
| Audit fixes (other AI's list, verified) | figures_v6 F1/F2/F3, tables_v6, §2.2, §3.4, Fig. 3 caption (both v6 files) | F2A: HKSJ CI and p (0.098) replace Wald; F3C: study-identity probe removed (title and caption too); F1C: subset bar uses within-study AUROC and says so; 0.5907 → 0.5905 (v4 value); §2.2 states the 6 CM_UNINA_FFOOD keys that cross the tech-shift splits; export tables: TODO column dropped, NaN → – |
| 6 content notes (sciwrite report) | Abstract, 3.2, 4.1, 4.2, 4.4, Limitations 1–2 (both v6 files) | Abstract states the Naples-fold weight without 'because'; UNINA_SM_2025 = largest of 3 powered studies; 'excludes chance' → 'makes chance unlikely' (2×); 'without a learned weight' → 'without a negative recipe weight'; Thermus signal 'mainly' from one cohort; 'The gain' → 'Any gain' |
| v6 fixes found by the v7 check | §2.2 tech-shift keys; §4.2 Zhang citation (3 v6 files; PDF re-rendered, 29 pages) | 6 tech-shift keys = 5 CM_UNINA_FFOOD + WolfeBE_2014 Jasper_Hill_Farm (key overlap check); Zhang 2026 compared neural methods with LightGBM, and LightGBM beat Elastic Net (LOSO 0.827 vs 0.809), so the linear-parity clause now cites Topçuoğlu only and Zhang for neural vs tree |
