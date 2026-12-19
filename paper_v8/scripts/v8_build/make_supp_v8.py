# -*- coding: utf-8 -*-
import re, sys, pandas as pd
sys.path.insert(0, "/tmp/claude-0/s/062788710400/scratchpad/v8/text")
from supp_tables import s3a, s3b, s3c, s4, s5, s6
SRC = "/home/user/amin_gouda/paper_v7.3/SUPPLEMENTARY_MATERIAL_IJFM_v7.md"
DST = "/home/user/amin_gouda/paper_v8/SUPPLEMENTARY_MATERIAL_IJFM_v7.md"
s = open(SRC, encoding="utf-8").read()
def rep(old, new, cnt=1):
    global s
    n = s.count(old); assert n == cnt, (old[:80], n); s = s.replace(old, new)
def rep_block(start_marker, end_marker, new):
    global s
    i = s.index(start_marker); j = s.index(end_marker, i)
    s = s[:i] + new + s[j:]
# ---- S1
rep("Two-way hold-out between UNINA (*n* = 373) and non-UNINA laboratories (*n* = 529, including 315 profiles from 6 mixed labs; confirmatory within mixed studies)",
    "Two-way hold-out between UNINA (*n* = 381, including `MASTER_WP4_TEAGASC_1`) and non-UNINA laboratories (*n* = 515, including 315 profiles from 5 mixed labs; confirmatory within mixed studies)")
rep("over the laboratory groups present (4 and 10, respectively)", "over the laboratory groups present (4 and 8, respectively)")
rep("| | Tier 2B: LGO (18 groups), LOSO (22 studies), sensitivity | 18-group LGO (confirmatory); 22-study LOSO; LGO without optional thermization (*n* = 825, 540 keys); per-lab LGO across 7 mixed labs; 200 permutations |",
    "| | Tier 2B: LGO (12 groups), LOSO (22 studies), sensitivity | 12-group LGO (confirmatory); 22-study LOSO; LGO without optional thermization (*n* = 819, 529 keys); per-lab LGO across 6 mixed labs; 200 permutations |")
rep("core ↔ rind transfer (*n* = 623 core, 218 rind; exploratory)", "core ↔ rind transfer (*n* = 623 core, 212 rind; exploratory)")
# ---- Supplementary Methods 2
rep("- **MetaRefSGB builds:** Profiles span Mar22 (12 studies, 309 profiles)", "- **MetaRefSGB builds:** Profiles span Mar22 (12 studies, 303 profiles)")
rep("- **Unnamed product keys:** The 207 records that fell back to sample ID comprise 198 in single-class studies (including 4 in `YangC_2021`) and 9 in `WalshAM_2020`.",
    "- **Laboratory groups (primary):** Each study forms its own group except: UNINA = `CM_UNINA_FFOOD`, `UNINA_SM_2025`, `MASTER_WP4_UNINA_1`, `MASTER_WP4_UNINA_2`, `DeFilippisF_xxxx` and `MASTER_WP4_TEAGASC_1` (the latter extracted at Teagasc but processed with the MASTER extraction kit and sequencing platform of the UNINA MASTER datasets); Teagasc = `WalshAM_2020`, `BertuzziAS_2018`, `QuigleyL_2016`, `LeechJ_2020` (one research group; ENA submitter Teagasc); Parma = `MilaniC_2019`, `FontanaF_2023` (University of Parma); Dutton = `WolfeBE_2014`, `SaakC_2023` (one principal investigator). No duplicate samples crossed groups (checked by run, BioSample, MD5 and profile similarity). Supplementary Table S7 reports the alternative groupings.\n"
    "- **Source-record corrections:** (i) Rind and core of one cheese under one product key: `UNINA_SM_2025` pecorino wheels C (SRR34821028/29) and D (SRR34821020/23), previously keyed by compartment; `WalshAM_2020` pairs CS_32, CS_41, CS_47 and CS_42 with CS_R42 (\"Mild\"); `LeechJ_2020` wagashi FS00a/b. (ii) `SantAnnaMF_2025` SRR30729963 keyed to cheese W (library WCS2). (iii) Milk species from product names: `CM_UNINA_FFOOD` FFOOD_248 and FFOOD_281 (buffalo mozzarella) to water buffalo, FFOOD_321, 323, 328 and 407 (pecorino) to sheep; probe FFOOD_224 to water buffalo and FFOOD_226 to sheep; `WolfeBE_2014` 894_Twig_Tomme to goat. (iv) Six `BertuzziAS_2018` profiles (ERS2032125–ERS2032130; ENA titles D1–D3, S1–S3) are commercial smear-culture mixes and were excluded. The override and exclusion files are archived with the scripts.\n"
    "- **Unnamed product keys:** The 192 records that fell back to sample ID comprise 190 in single-class studies (including 4 in `YangC_2021`) and 2 in `WalshAM_2020`.")
rep("- **Tier sample counts:** The non-UNINA laboratories in Tier 1B (*n* = 529) include 315 samples across 6 mixed labs. Core-versus-rind transfer (*n* = 623 core vs. 218 rind) excludes 61 samples labeled neither or both.",
    "- **Tier sample counts:** The non-UNINA laboratories in Tier 1B (*n* = 515) include 315 samples across 5 mixed labs. Core-versus-rind transfer (*n* = 623 core vs. 212 rind) excludes 61 samples labeled neither or both.")
rep("- **Within-study pairs per mixed laboratory (6,811 total):** UNINA 3,271; `GardonH_2025` 1,856; `WalshAM_2020` 684; `FalardeauJ_2023` 640; `SantAnnaMF_2025` 192; `WolfeBE_2014` 96; `SaakC_2023` 72.",
    "- **Within-study pairs per mixed laboratory (6,811 total):** UNINA 3,271; `GardonH_2025` 1,856; Teagasc (`WalshAM_2020`) 684; `FalardeauJ_2023` 640; `SantAnnaMF_2025` 192; Dutton 168 (`WolfeBE_2014` 96, `SaakC_2023` 72).")
rep("Core-versus-rind transfer shared 10 product keys (6 in `GardonH_2025`, 3 in `SantAnnaMF_2025`, and 1 in `MASTER_WP4_TEAGASC_1`).",
    "Core-versus-rind transfer shared 13 product keys (6 in `GardonH_2025`, 3 in `SantAnnaMF_2025`, 2 in `UNINA_SM_2025`, 1 in `LeechJ_2020`, and 1 in `MASTER_WP4_TEAGASC_1`).")
rep("- **Conformal splits inside UNINA:** 56/22/22 nominal and 54/22/24 realized, with 8 pasteurized calibration products (8–15 samples) per split. The pasteurized threshold was infinite in 1 of 5 splits at $\\alpha = 0.10$ (the split with 8 calibration samples) and in all 5 splits at $\\alpha = 0.05$; Table 3 reports mean coverage across the five splits.",
    "- **Conformal splits inside UNINA:** 56/22/22 nominal and 55/22/23 realized, with 8 pasteurized calibration products (8–15 samples) per split; `MASTER_WP4_TEAGASC_1` (one product key) always fell in training. The pasteurized threshold was infinite in 2 of 5 splits at $\\alpha = 0.10$ (the splits with 8 calibration samples) and in all 5 splits at $\\alpha = 0.05$; Table 3 reports mean coverage across the five splits.")
# ---- FS1 caption
rep("(790 cFMD binary records plus 164 recovered profiles = 954 candidates; 52 excluded; <em>N</em> = 902)",
    "(790 cFMD binary records plus 164 recovered profiles = 954 candidates; 58 excluded, including 6 commercial culture mixes; source-record corrections; <em>N</em> = 896)")
# ---- S3
rep("## Supplementary Table S3. Recipe-Matched Conditional Permutation Results (*N* = 902; Sensitivity Analysis)", "## Supplementary Table S3. Recipe-Matched Conditional Permutation Results (*N* = 896; Sensitivity Analysis)")
rep("fixed-*C* (*C* = 0.05) 18-group LGO CLR logistic regression pipeline", "fixed-*C* (*C* = 0.05) 12-group LGO CLR logistic regression pipeline")
rep_block("| Readout | Observed AUROC |", "\n\n### S3B.", s3a())
b, tot = s3b()
rep("### S3B. Matched Cells Holding Both Milk Classes (14 cells, 2,901 sample pairs, 1,868 product pairs, 216 product units)",
    f"### S3B. Matched Cells Holding Both Milk Classes (14 cells, {tot['pairs']:,} sample pairs, {tot['prodpairs']:,} product pairs, {tot['units']} product units)")
rep_block("| Cell (`study × technology × starter`) |", "\n\n### S3C.", b)
c, nm, nr = s3c()
rep("### S3C. Biomarker Prevalence Direction Inside the 14 Matched Cells (216 product units;", f"### S3C. Biomarker Prevalence Direction Inside the 14 Matched Cells ({tot['units']} product units;")
rep_block("| Taxon | Product-pair-weighted diff.", "\n\n*Notes:* The last column", c)
assert (nm, nr) == (9, 1)
# ---- S4
rep("## Supplementary Table S4. Top 12 species-level genome bins (SGBs) ranked by exact linear SHAP attribution across 902 cheeses, with 10-mixed-study consistency",
    "## Supplementary Table S4. Top 12 species-level genome bins (SGBs) ranked by exact linear SHAP attribution across 896 cheeses, with 10-mixed-study consistency")
rep_block("| Species (MetaPhlAn 4 SGB) |", "\n\n---\n\n## Supplementary Table S5.", s4(0.5929))
# ---- S5
rep("## Supplementary Table S5. Exploratory ΔAUROC Contrasts Not in the Holm Family (*N* = 902)", "## Supplementary Table S5. Exploratory ΔAUROC Contrasts Not in the Holm Family (*N* = 896)")
t5, snc = s5()
rep_block("| Contrast (*n* \\| product keys) | Scope | Baseline (recipe) | Comparator | ΔAUROC [95% CI] | *p*<sub>boot</sub> |", "\n\n*Notes:* P/A stack", t5)
rep("On selected non-cooked LGO, learned stacking scored 0.6808.", f"On selected non-cooked LGO, learned stacking scored {snc:.4f}.")
# ---- S6
rep("## Supplementary Table S6. Class-Conditional Conformal Operating Characteristics for UNINA → All Other-Lab Targets ($\\alpha = 0.10$, *N* = 902)",
    "## Supplementary Table S6. Class-Conditional Conformal Operating Characteristics for UNINA → All Other-Lab Targets ($\\alpha = 0.10$, *N* = 896)")
rep_block("| Split (*n* cal raw/past.; *n* test) |", "\n\n*Notes:* Rows use all non-UNINA", s6())
rep("*Notes:* Rows use all non-UNINA test profiles (*n* = 529)", "*Notes:* Rows use all non-UNINA test profiles (*n* = 515)")
# ---- S7
S7 = open("/tmp/claude-0/s/062788710400/scratchpad/v8/text/s7_section.md", encoding="utf-8").read()
rep_block("## Supplementary Table S7.", "\n---\n\n## Supplementary Data Files", S7)
# ---- data files
rep("Complete 22-study metadata summary (`N = 902`, `552` product keys,", "Complete 22-study metadata summary (`N = 896`, `541` product keys, laboratory groups,")
rep("Top 25 SHAP-ranked SGBs plus *Lacticaseibacillus rhamnosus* (rank 27) with 18-fold LGO coefficients",
    "Top 25 SHAP-ranked SGBs plus *Lacticaseibacillus rhamnosus* (rank 28) with 12-fold LGO coefficients")
open(DST, "w", encoding="utf-8").write(s)
print("supplement written", len(s))
