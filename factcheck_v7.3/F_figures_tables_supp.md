# F. Figures, tables, supplement, cross-references, MD/tex sync (v7.3 fact check)

Scope: `paper_v7.2/IJFM_SUBMISSION_LATEX/manuscript_ijfm_cas_sc.tex` (authoritative), figures F1-F7 and FS1 (PNG viewed directly; PDFs text-extracted and identical in content to the PNGs; `paper_v7.2/figures/` is byte-identical to `IJFM_SUBMISSION_LATEX/figures/`), `supplementary/SUPPLEMENTARY_MATERIAL_IJFM_v7.md` and `Supplementary_Material_IJFM.pdf` (numbers identical to the md), `tables/T1-T4.csv`, `results_v5/`, `MANUSCRIPT_IJFM_v7.2.md`. Nothing was edited except this report.

Bottom line: no number printed in any figure, caption or table contradicts the text or the data files. Every `\ref` resolves, figures/tables are first cited in numeric order, and all panel letters cited in the text exist. The problems are citation/label hygiene, naming and presentation, listed below (none changes a scientific result).

## 1. Problems (ordered by importance)

| # | Location | Issue | Evidence | Verdict | Exact fix |
|---|---|---|---|---|---|
| 1 | Main text Sec. 3.6, sentence on *L. casei* (rank 16) and *L. rhamnosus* (rank 27): "(Fig. 5B; Supplementary Table S4)" | Supplementary Table S4 has only the **top 12** SGBs. The *L. casei* and *L. rhamnosus* prevalences quoted in the text (4/10 vs 0/10, 15.3% vs 1.0%; 5/10 vs 0/10, 27.4% vs 9.9%) exist only in `T4_top_sgbs_within_mixed_audit.csv` (rows rank 16 and 27; csv values 0.1526/0.0100 and 0.2741/0.0994, 4/0 and 5/0). A reader of the supplementary PDF cannot find them | Supp. md line "Top 12 species-level genome bins"; T4 csv has 26 rows | MISSING | Either append the two rows to Supplementary Table S4 (and retitle "Top 12 plus rank 16 and 27"), or change the sentence to "(Supplementary Table S4; Supplementary Data T4 for ranks 16 and 27)" |
| 2 | Main text, Methods 2.2, 3.1, 3.2, 3.5 ("Supplementary Table T2", "Supplementary Tables S5 and T2", "Supplementary Table T3") vs main "Table 1/2/3" and Supplementary "Table S1-S6" | Three overlapping table series (main Table 1-3, Supp. Table S1-S6, CSV "Table T1-T4"). "T2/T3" are only CSV files, not in the supplementary PDF, and "Table T1" collides visually with "Table 1" | Appendix A defines "CSV tables T1-T4" | INCONSISTENT-NAME | Rename CSV series to "Supplementary Data D1-D4" (files `D1_...csv`), or at minimum write "Supplementary Data File T2 (csv)" at every mention (5 mentions in tex; 4 file labels in supp. md "Supplementary Data Files") |
| 3 | Supp. Table S1, row "Tier 1B" vs Supp. Methods Sec. 2 "Tier sample counts" | S1 says non-UNINA laboratories "(n = 529, 6 mixed labs; ...)", implying all 529 come from 6 mixed labs. Sec. 2 (and main text, Table 2 row "UNINA to other labs (315 | 182)") says 315 of the 529 are from the 6 mixed labs | Supp. md S1 vs Sec. 2 bullet; T3 csv n_test 529 (all) vs 315 (mixed) | INCONSISTENT | In S1 write "non-UNINA laboratories (n = 529, of which 315 from the 6 mixed labs)" |
| 4 | `FS1_cohort_flowchart` (box "Optional-Treatment PDOs") | Text reads "cFMD pasteurization = Facoltative" (Italian/cFMD label), whereas the whole manuscript says "optional-heat-treatment" | FS1 PNG/PDF | INCONSISTENT-NAME | Regenerate FS1 with "cFMD pasteurization = Facultative (optional)"; if "Facoltative" is the literal cFMD category value, add quotes: `"Facoltative" (= optional)` |
| 5 | `T1_strict_22study_cohort.csv`, row MASTER_WP4_TEAGASC_1, column BioProject_Accession | "PRGEB63604" is a typo for ENA project PRJEB63604 (prefix PRJEB). Also separators are inconsistent (`PRJNA1233909|PRJNA1299487` uses a pipe, all other multi-accession cells use ", ") | T1 csv | MISMATCH (typo) | Replace `PRGEB63604` with `PRJEB63604`; change the pipe in the UNINA_SM_2025 row to ", ". Fix in both `paper_v7.2/tables/` and `supplementary/` copies and in the generating script |
| 6 | `SUBMISSION_CHECKLIST.md` row "Figures (5)" | Manuscript has 7 main figures (F1-F7) plus FS1; checklist lists only F1-F5. `F6_taxon_by_study_heatmap`, `F7_community_map_and_variance`, `FS1_cohort_flowchart` have **no generating script anywhere in the repo** (grep over `*.py` finds F1-F5 only: `generate_paper_figures_v7.py`, `rebuild_f1_f5_190mm.py`), so they cannot be regenerated or audited from code | grep of repo | MISMATCH / provenance gap | Change checklist to "Figures (7) F1-F7"; commit the script(s) that produced F6, F7, FS1 (and S1) before archiving the Zenodo release cited in Data availability |
| 7 | Fig. 6 column labels and Fig. 7A legend/annotations vs study codes in Table 1/T1 | Short labels differ from official codes: heatmap "CM_FFOOD" (code CM_UNINA_FFOOD), "MASTER_UNINA_1" (MASTER_WP4_UNINA_1), "DeFilippisF" (DeFilippisF_xxxx), "GardonH'25", "WalshAM'20"; Fig. 3C axis "WolfeBE", "GardonH*", "UNINA (165 keys)" (no year); Fig. 7A annotations "GardonH '25" vs its own legend "GardonH_2025" | PNGs | INCONSISTENT-NAME | Use the exact codes (`CM_UNINA_FFOOD`, `MASTER_WP4_UNINA_1`, `DeFilippisF_xxxx`, `GardonH_2025`, ...) in axis labels, or add one caption sentence: "Study labels are abbreviated; full codes in Table 1" |
| 8 | Fig. 1C, Fig. 3A/3B/3C (bar charts) | Bars are drawn from a truncated baseline (F1C y-axis starts about 0.25; F3A/B at 0.4; F3C at 0.35), visually exaggerating differences (e.g. recipe 0.746 vs CLR 0.748; HGB 0.712 vs LGBM 0.750). Fig. 1C x-labels use undefined abbreviations "ws", "non-cook.", "meta."; caption says "dashed divider" but the divider is dotted | PNGs | MISMATCH (presentation) | Start bars at 0.0 or 0.5 (chance) with the 0.5 line, or replace by dot plots; define "ws = within-study" in the Fig. 1 caption and change "dashed" to "dotted" |
| 9 | Fig. 2A footnote "*Starter culture unreported (recipe AUROC 0.50 when both tech & starter missing)" vs Table 2 note | The asterisked labs include GardonH_2025 whose recipe AUROC is 0.6616 (technology reported), so "0.50" holds only for SantAnnaMF_2025 and SaakC_2023. Table 2 note words this correctly ("and curd technology in SantAnnaMF and SaakC") | T2 csv: Gardon recipe 0.6616; SantAnna/Saak 0.5000 | MISMATCH (wording) | Footnote: "*Starter culture unreported (recipe AUROC is 0.50 where curd technology is also missing: SantAnnaMF_2025, SaakC_2023)" |
| 10 | Results 3.6 / Discussion 4.3 / Conclusions: "*L. paracasei*", "*L. delbrueckii*", "*L. casei*", "*L. rhamnosus*", "*L. fermentum*" | Abbreviation "L." stands for Lacticaseibacillus, Lactobacillus and Limosilactobacillus in the same paragraphs (after the 2020 genus split); Discussion uses abbreviations only, full names are spelled out earlier in Results | tex lines 303, 345 | INCONSISTENT-NAME (minor) | Keep full genus on first use in each section (Discussion 4.1/4.3), or abbreviate as "Lc. paracasei / Lb. delbrueckii / Lm. fermentum" and add one sentence stating the convention |
| 11 | Supplement structure | Supp. md order is S1 (inside Methods heading), Fig S1, S2, S3, S4, Data Files, **S5, S6**, References; S1 has no "Supplementary Table S1" caption of its own (it is a heading "Supplementary Table S1" only inside the Methods title) | md headings | INCONSISTENT (layout) | Move S5/S6 above "Supplementary Data Files" and give S1 its own caption line "Supplementary Table S1." |
| 12 | Supp. Table S1 Tier 2A "selected-starter uncooked/semi-cooked subset" vs main "non-cooked curds" | Same subset (n = 168 = 119 uncooked + 49 semi-cooked selected-starter, Fig. 1B), two wordings | Fig 1B counts; T2 csv tier `SelectedNonCooked` | INCONSISTENT-NAME (minor) | Use one wording, e.g. "selected-starter uncooked and semi-cooked (non-cooked) curds" at first use in both |

## 2. Verified items (all OK)

### 2.1 Numbers printed inside figures vs text and data

| Location | Check | Evidence | Verdict |
|---|---|---|---|
| F1A | 22 study bars, N = 902, 10 mixed/12 single-class, per-study n | = Table 1 and `T1` csv (sums 902; raw 656; past 246; keys 552) | OK |
| F1B | cell n sum to 902; 42-51% selected; 88.7%->"89%" NWC pasta filata; 1% (1.2%); 89%/84% no-starter | text Sec. 3.1; n per technology 277/78/186/96/265 match Tier 3 n | OK |
| F1C | 0.36/0.77/0.79; 0.53/0.746/0.748; 0.59/0.50/0.73; 0.50/0.60/0.77; 0.60/0.81/0.82 | `phase1_v3_summary.csv` (Gauge_Technical, Gauge_Metadata, Bio_CLR_LogReg per tier) | OK |
| F2A | 6 Holm rows (+0.057/0.117, -0.041/0.919, +0.052/1.000, +0.160/0.001, +0.018/1.000, +0.083/0.127), pooled +0.070, 7 held-out labs, HKSJ +0.124 (p 0.072, I2 80.6%), +0.104 (p 0.053, I2 79.2%) | Table 2, `T2` csv, text | OK |
| F2B | legend means 0.507/0.592/0.682; observed 0.737, 0.826; p 0.005/0.001; "+0.174" | `phase1_perm_null_200_v4.csv` means 0.5074/0.6818; `side_a_v5_summary.json` 0.5922; 0.6818-0.5074 = 0.1744 | OK |
| F3A | 0.526, 0.746, 0.748, 0.738, 0.731, 0.712, 0.744, 0.750, 0.776, 0.825, 0.829, 0.834 | summary csv Tier2B LGO within-study | OK |
| F3B | 0.821/0.789/0.815/0.492; 0.748/0.742/0.762/0.635 | same | OK |
| F3C | per-lab recipe/CLR/stack bars; key counts (21, 3, 126, 165, 15, 14, 3) | `T2` + summary csv; Table 2 | OK |
| F4A | 7 splits, coverages | `T3` csv (e.g. 0.879/0.858/0.976; 0.745/0.594/0.998; 0.906/0.980/0.550; 0.946/0.993/0.489) | OK |
| F4B | 18 points (9 CLR, 9 stacking); labelled points (28.8/95.4, 14.0/93.7, 45.8/71.5, 26.0/85.1, 42.8/79.2, 43.7/54.9) | `T3` csv, Table S6 | OK |
| F4C | 83/16/1; 44/40/17; 0/95/5; n = 103/78/19 | `phase1_facoltative_v3.csv` crosstab: raw 86/16/1, past 34/31/13, DecadtH 0/18/1; 33 of 34 raw calls from UNINA | OK |
| F5A | n = 313+134+59+51+8+21 = 586; 53.4% ungrouped; per-SGB 0.025/0.175/0.051; SHAP sums | `phase1_guild_summary_v3.csv` | OK |
| F5B | 16 SGBs, same-sign counts (5,5,6,8,5,3,2,6,3,6,1,2,8,4,2,4), starter tags | `T4` csv, Table S4, `phase1_top_sgbs_v3.csv` | OK |
| F5C | 11 taxa +0.589 (8/0) ... -0.041 (3/5); axis "1,868 product pairs" | Table S3C; S3B product-pair sum recomputed = 1,868 | OK |
| F6 | 18 rows (top 16 + *S. harbinensis*, *L. rhamnosus*); study keys 110/16, 56/22, 24/10, 16/6, 2/12, 4/11, 11/2, 36/3, 2/1, 1/2; six hatched studies; right-hand "x/10 vs y" and 14-cell columns (spot-recounted from cell values for *E. faecalis*, *Brevibacterium*, *Thermus*, *L. delbrueckii*) | T1 csv Raw_Keys/Past_Keys (dual keys: Wolfe 22, CM_UNINA_FFOOD 39); T4 csv; Table S3C | OK |
| F7 | PC1 11.9%, lab R2 54.4%, PC2 9.5%, r(PC1,richness) -0.17, curd/starter 41%, milk 3/4/19, richness 39/35, after-centering lab R2 0.0%, milk 0.6/1.0/5.3%, LGO 0.6346; legend n sums 902 (373+132+42+128+56+55+32+22+18+44); "Other 9 labs" = 18 - 9 | text Sec. 3.7, Table 1 | OK |
| FS1 | 790 + 164 = 954; 954 - 52 = 902 (36 + 13 + 3); 201 - 1 = 200 (103 raw/97 past; 181 + 19); 238 audited = 132+32+56+18; 22 relabeled = 16 + 6; 77 opt. therm. (10+3+13+3+48); 7 labs, 6,811 pairs, 207 fallbacks, 445/199, 14 cells/2,901 pairs | Table 1, Methods 2.1, supp. S2/S3 | OK |

### 2.2 Captions vs figures
All seven main captions and the FS1 caption match their figure content: panel letters A-C (F1, F3, F4, F5), A-B (F2), A-D (F7); heatmap: 18 rows, hatching for <5 keys (6 studies = "Six of 10 mixed studies" in Limitations), colour clip +-75, "dots = absent". Fig. 4 caption "UNINA->others all uses 529 targets (Table S6)" matches Table S6 (n = 529; stacking point labelled in F4B as stated in the supplement).

### 2.3 Panel references in text
Fig. 1A-B, 1C; 2A, 2B; 3A, 3B, 3C; 4A, 4A-B, 4C; 5A, 5B, 5C; 7 / 7B all exist and show what is claimed. Supplementary Table S3C is cited for Fig. 5C and Fig. 6 and has the claimed content (9 of 12 match; delbrueckii reverses; Thermus zero net; raffinosi absent; Brevibacterium 11/2 = 13 informative cells).

### 2.4 Supplementary Tables S1-S6, Fig. S1, T1-T4
- All of S1, S2, S3 (A, B, C), S4, S5, S6 and Fig. S1 exist and are cited in the main text with the right content. The Supplementary PDF numbers equal the md (digit-multiset comparison; only PDF page numbers differ).
- Cross-checks passed: S3B pairs sum to 2,901; units 149 raw + 67 past = 216; product pairs sum 1,868; complete-metadata cells = 929 (640 + 241 + 48); S3A p-values (141+1)/1001 = 0.1419 (`side_a_v5_summary.json`); within-study pairs UNINA 3,271 + 1,856 + 684 + 640 + 192 + 96 + 72 = 6,811 (UNINA 48.0%, Gardon 27.3%); MetaRefSGB builds 309 + 329 + 264 = 902; 207 fallbacks = 198 + 9; 61 core/rind unlabeled = 902 - 623 - 218; S5 rows equal `T2` csv (and P/A-stack rows equal `phase1_v3_deltas.csv`); S6 equals `T3` csv; Table 3 equals `T3` csv for all 10 rows; T3 has 36 configurations, T2 has 202 rows, T4 has 26 rows (top 25 + *L. rhamnosus*, rank 27 confirmed against `phase1_top_sgbs_v3.csv`).
- Study counts: N = 902, 22 studies, 18 lab groups, 10 mixed/12 single-class (n = 640/262), 7 mixed labs, 552 keys, 656/246 consistent across main text, Table 1, T1, Fig. 1/7, FS1, supplement.

### 2.5 Taxon names
- *Thermus thermophilus* (SGB17566, Deinococcota) and *Streptococcus thermophilus* (SGB8002, starter guild, masked) are distinct SGBs in `phase1_top_sgbs_v3.csv`; no figure/table/text conflates them. Main text, F5/F6, S3C and S4 use *Thermus thermophilus* only; *Streptococcus thermophilus* appears only in the supplement masked-starter list (correct). Pink-defect cohort (QuigleyL_2016) attribution, 48 vs 19 detections and 10 of 48 recomputed from data (48.0, 19.0, prev 1.0 x 10).
- Current genus names (Lacticaseibacillus, Limosilactobacillus, Lactiplantibacillus, Lentilactobacillus, Schleiferilactobacillus) are used consistently in figures, tables, text, T4; *Lactobacillus delbrueckii/helveticus* and *Lactococcus cremoris* are the valid current names and identical everywhere. No leftover *Lactobacillus casei/paracasei/rhamnosus* or "Str. thermophilus".

### 2.6 `\ref` / `\label`
- Every `\ref` resolves (0 undefined). Labels never referenced: section labels only (harmless).
- First-mention order: Table 1 (line 98) < Fig. 1 (191) < Table 2 and Fig. 2 (203, same sentence, Table 2 listed first but numbered tables/figures are independent series) < Fig. 3 (253) < Table 3 and Fig. 4 (265) < Fig. 5 (301) < Fig. 6 (303) < Fig. 7 (319): numeric order correct; each float sits within about 1-6 lines of its first citation in the source. Float numbering equals the hard-coded "Table 2/Table 3" used in the supplement and `Fig. 4B` in S6.
- All 82 cited keys exist in `references.bib`.

## 3. MANUSCRIPT_IJFM_v7.2.md vs tex (tex authoritative)

Paragraph-level token diff (citations, section numbers, markup normalised): **no content difference in the Abstract, Introduction, Methods, Results, Discussion, Limitations or Conclusions; the three tables (all rows and notes) and all seven figure captions are identical.** Remaining differences are formatting only:

| Item | tex | md | Action |
|---|---|---|---|
| Section/figure/table cross-references | `\ref` auto-numbers | hard-coded "Section 2.3", "Table 2", "Eq. 2" (numbers match the tex numbering) | none, but md will drift if sections are re-ordered |
| Citations | natbib keys | rendered author-year; Table 1 "Primary source" column and Fig. 5 caption cite *Salter et al.* in running text | none |
| Appendix A / supplement pointer | `Supplementary_Material_IJFM.pdf` and "CSV tables T1-T4" | `SUPPLEMENTARY_MATERIAL_IJFM_v7.md` and `tables/T1-T4` | update md if it is shipped (see item 2 for naming) |
| Declarations | `\section*` blocks (competing interests, funding, AI, acknowledgements, data) | single "Author disclosures and statements" block, "Competing interests: None declared" vs tex "no known competing financial interests or personal relationships" | none (placeholders `[AUTHORS: ...]` identical) |
| Front matter | `\ead`, `\credit`, `\affiliation` | Authors/Affiliations/CRediT lines | none |
| Duplicate supplement md | `supplementary/SUPPLEMENTARY_MATERIAL_IJFM_v7.md` | `paper_v7.2/SUPPLEMENTARY_MATERIAL_IJFM_v7.md` | differ only in image path (`../figures/` vs `figures/`) and file-name strings in "Supplementary Data Files" |
| Figures/tables | PNG = PDF content (checked via pdftotext), identical in `figures/` and `IJFM_SUBMISSION_LATEX/figures/` | same | none |

Reference list: 84 entries in md, 84 keys in `references.bib` (cited 82 plus Breiman1996/Gloor2017 cited via `\citealp`).
