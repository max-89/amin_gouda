#!/usr/bin/env python3
"""Supplementary Fig. S1: cohort curation flowchart (paper v8 primary analysis). Env: FIG_DIR."""
import os
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
FIG_DIR = Path(os.environ["FIG_DIR"])
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"], "pdf.fonttype": 42})
W, H = 190.0 / 25.4, 150.0 / 25.4
fig = plt.figure(figsize=(W, H)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
def box(x, y, w, h, ec, fc, title, lines, fs=6.9, tfs=7.6):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.25,rounding_size=0.9", lw=1.4, ec=ec, fc=fc))
    n = len(lines); top = y + h - 2.4
    ax.text(x + w / 2, top, title, ha="center", va="top", fontsize=tfs, fontweight="bold", color="#0F172A")
    step = (h - 5.8) / max(n, 1) if n else 0
    step = min(step, 3.35)
    for i, l in enumerate(lines):
        ax.text(x + w / 2, top - 3.9 - i * step, l, ha="center", va="top", fontsize=fs, color="#1E293B")
def arrow(x, y0, y1, c):
    ax.add_patch(FancyArrowPatch((x, y0), (x, y1), arrowstyle="-|>", mutation_scale=9, lw=1.6, color=c))
BL, GR, RD, PU, BK, GY = "#1D6FA5", "#1B7A68", "#B83A2D", "#7D4E9F", "#0F172A", "#64748B"
LX, LW, RX, RW = 2.0, 60.5, 65.5, 32.5
box(LX, 86.5, LW, 11.5, BL, "#EFF6FF", "cFMD v1.3.2 Binary Records: 790 Profiles",
    ["Labeled raw or pasteurized in cFMD; 1 unverified study omitted", "(BuzzancaD_2024, PRJNA1160470); MetaPhlAn 4 SGB profiles"])
arrow(LX + LW / 2, 86.3, 83.6, GR)
box(LX, 61.0, LW, 22.3, GR, "#ECFDF5", "Audit of 4 Cohorts: 790 + 164 = 954 Candidates",
    ["2 omitted mixed studies recovered (+164 profiles):",
     "\u2022 GardonH_2025 (PRJEB64630): +132 (excl. 9 milk, 2 thermized, 1 unspec.)",
     "\u2022 SantAnnaMF_2025 (PRJNA1162899): +32 (Cheeses C, W raw vs. P past.)",
     "2 mislabeled cohorts corrected (22 mislabeled raw profiles relabeled):",
     "\u2022 FalardeauJ_2023 (PRJNA863305): 16 raw (4 keys) / 40 past. (11 keys)",
     "\u2022 SaakC_2023 (PRJNA778418): 6 raw (Cheese C) / 12 past. (Cheeses A, B)"])
arrow(LX + LW / 2, 60.8, 58.1, RD)
box(LX, 34.0, LW, 23.8, RD, "#FEF2F2", "Exclusions and Record Corrections: 954 \u2212 58 = 896",
    ["\u2022 36 PfeferT_xxxx (PRJNA430402): E. coli-spiked enrichment broths",
     "\u2022 13 raw-labeled thermized samples (12 MASTER_WP4_UNINA_2, 1 WolfeBE_2014)",
     "\u2022 3 unmatched CM_UNINA_FFOOD records (FFOOD_301, FFOOD_303, FFOOD_305)",
     "\u2022 6 BertuzziAS_2018 smear-culture mixes, not cheese (ERS2032125\u2013ERS2032130)",
     "Corrected, not excluded: rind and core of 7 cheeses under one product key;",
     "9 milk-species codes from product names; SRR30729963 keyed to cheese W"])
arrow(LX + LW / 2, 33.8, 31.1, BK)
box(LX, 11.2, LW, 19.6, BK, "#F8FAFC", "Final Strict Benchmark Cohort: N = 896 Metagenomes",
    ["656 raw milk  |  240 pasteurized milk  |  2,822 union SGBs (1,406 non-zero)",
     "22 studies \u2192 12 provenance-based lab groups (UNINA n = 381)",
     "6 mixed labs (10 mixed studies, n = 640, 6,811 pairs)  |  12 single-class (n = 256)",
     "541 product keys (192 unnamed sample-ID fallbacks)  |  77 opt. thermization",
     "Complete-metadata subset: n = 445 (199 keys)  |  14 matched cells: 2,901 pairs"])
box(RX, 86.5, RW, 11.5, PU, "#F5F3FF", "Optional-Treatment PDOs: 201", ["cFMD pasteurization = Facoltative", "(PDO rules permit raw or past.)"])
arrow(RX + RW / 2, 86.3, 74.6, PU)
box(RX, 60.0, RW, 14.3, RD, "#FEF2F2", "Profile Screening (\u22121 excluded)", ["\u2022 1 record lacked a MetaPhlAn 4", "profile (CM_UNINA_FFOOD", "FFOOD_293)"])
arrow(RX + RW / 2, 59.8, 46.8, PU)
box(RX, 11.2, RW, 35.3, PU, "#F5F3FF", "External PDO Probe: n = 200",
    ["103 raw-declared  |  97 past.", "Pre-specified out-of-sample probe", "181 from strict-cohort labs", "(scored strictly leave-lab-out", "at conformal \u03b1 = 0.10)",
     "19 unseen DecadtH_2024 Gouda", "(pasteurized; 16 of 19 abstained)"])
box(LX, 1.2, 96.0, 7.6, GY, "#F1F5F9", "", [])
ax.text(50, 6.3, "Strict fold hygiene: all prevalence filters, CLR centering, and scaling fit inside outer training folds only;", ha="center", va="center", fontsize=7.0, fontweight="bold", color="#1E293B")
ax.text(50, 3.6, "no product key shared across cross-validation or LGO partitions.", ha="center", va="center", fontsize=7.0, fontweight="bold", color="#1E293B")
FIG_DIR.mkdir(parents=True, exist_ok=True)
fig.savefig(FIG_DIR / "FS1_cohort_flowchart.png", dpi=600, facecolor="white")
fig.savefig(FIG_DIR / "FS1_cohort_flowchart.pdf", facecolor="white")
print("FS1 saved")
