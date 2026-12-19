#!/usr/bin/env python3
"""
Rebuild existing submission figures F1-F5 at exact 190.0 mm print width with all text >= 7.0 pt,
no in-figure titles (panel letters A/B/C only), Type-42 embedded vector PDF + 600-DPI PNG,
and identical underlying data, values, and colors from generate_paper_figures_v7.py.

v8: reads RES_DIR (one folder with the run's phase1_* outputs, side-A outputs and oof/) and writes to FIG_DIR,
both from environment variables; lab-group labels and per-lab rows follow the run's own laboratory groups.
"""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Patch
import numpy as np
import pandas as pd

import os
RES_DIR = Path(os.environ["RES_DIR"])
FIG_DIR = Path(os.environ["FIG_DIR"])
N_LAB = int(json.loads((RES_DIR / "phase1_v3_results.json").read_text(encoding="utf-8"))["n_lab_groups"])
LAB_NAME_F2 = {"UNINA": "UNINA", "TEAGASC": "Teagasc (WalshAM)", "DUTTON": "Dutton (WolfeBE, SaakC*)", "PARMA": "Parma",
               "GardonH_2025": "GardonH_2025*", "SantAnnaMF_2025": "SantAnnaMF_2025*", "SaakC_2023": "SaakC_2023*",
               "FalardeauJ_2023": "FalardeauJ_2023", "WolfeBE_2014": "WolfeBE_2014", "WalshAM_2020": "WalshAM_2020"}
# Fig. 3C axis labels: merged laboratories by group name, single-study laboratories by their exact study code
# (as in Fig. 2 and Table 1); * = starter culture unreported.
LAB_NAME_F3 = {"UNINA": "UNINA", "TEAGASC": "Teagasc", "DUTTON": "Dutton", "PARMA": "Parma",
               "GardonH_2025": "GardonH_2025*", "SantAnnaMF_2025": "SantAnnaMF_2025*", "SaakC_2023": "SaakC_2023*",
               "FalardeauJ_2023": "FalardeauJ_2023", "WolfeBE_2014": "WolfeBE_2014", "WalshAM_2020": "WalshAM_2020"}
AUROC_TICKS = np.arange(0.0, 1.0001, 0.2)  # bar charts of AUROC start at 0 (dashed line = chance, 0.5)
VAL_BOX = dict(boxstyle="square,pad=0.06", fc="white", ec="none")  # keeps the chance line off bar labels


W_MM = 190.0
W_IN = W_MM / 25.4  # 7.480315 in


def h_in(h_mm: float) -> float:
    return h_mm / 25.4


plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Liberation Sans", "Helvetica", "DejaVu Sans"],
    "mathtext.fontset": "custom",
    "mathtext.rm": "Liberation Sans",
    "mathtext.it": "Liberation Sans:italic",
    "mathtext.bf": "Liberation Sans:bold",
    "font.size": 8.0,
    "axes.labelsize": 8.0,
    "axes.labelcolor": "#1E293B",
    "xtick.labelsize": 7.4,
    "ytick.labelsize": 7.4,
    "xtick.color": "#334155",
    "ytick.color": "#334155",
    "legend.fontsize": 7.2,
    "legend.framealpha": 0.95,
    "legend.edgecolor": "#CBD5E1",
    "axes.edgecolor": "#475569",
    "axes.linewidth": 0.85,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "svg.fonttype": "none",
})

PAL = {
    "meta": "#52606D",
    "tech": "#B8C2CC",
    "clr": "#1D6FA5",
    "pa": "#4B9CD3",
    "comb": "#1B7A68",
    "eq": "#2E86AB",
    "mix_stack": "#0F5132",
    "concat": "#6B7280",
    "tree": "#4C78A8",
    "dl": "#D96B27",
    "dl_erm": "#E89C31",
    "scratch": "#9AA5B1",
    "warn": "#B83A2D",
    "raw": "#B83A2D",
    "past": "#25668F",
    "defect": "#7D4E9F",
    "abstain": "#E5B53B",
    "overall": "#2C3E50",
    "grid": "#CBD5E1",
}

HEAT_CMAP = LinearSegmentedColormap.from_list(
    "dairy_div", ["#25668F", "#6FA3C7", "#F7F4EA", "#DF816D", "#B83A2D"]
)


def fmt_species_tex(sp: str) -> str:
    clean = str(sp).replace("_", " ").strip()
    parts = clean.split(" ")
    if len(parts) >= 2:
        latin = r"\ ".join(parts[:2])
        rest = " " + " ".join(parts[2:]) if len(parts) > 2 else ""
        return rf"$\it{{{latin}}}${rest}"
    return clean


def style_axes(ax, grid_axis="y"):
    ax.set_axisbelow(True)
    if grid_axis in ("x", "y", "both"):
        ax.grid(axis=grid_axis, color=PAL["grid"], linestyle=":", linewidth=0.65, alpha=0.65)


def panel_letter(ax, letter: str, x=-0.10, y=1.035):
    ax.text(
        x, y, letter, transform=ax.transAxes,
        fontsize=10.5, fontweight="bold", color="#0F172A", va="bottom", ha="left",
    )


def save_exact(fig, stem: str):
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG_DIR / f"{stem}.png", dpi=600, facecolor="white")
    fig.savefig(FIG_DIR / f"{stem}.pdf", facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------------------
# F1: Cohort composition (A), Starter x Curd Tech (B), Benchmarks vs CLR (C)
# ---------------------------------------------------------------------------
def make_f1():
    audit = pd.read_csv(RES_DIR / "study_label_audit_20studies.csv")
    res_json = json.loads((RES_DIR / "phase1_v3_results.json").read_text(encoding="utf-8"))
    oof_lgo = pd.read_csv(RES_DIR / "oof" / "oof_Tier2B_LGO.csv")
    p1_sum = pd.read_csv(RES_DIR / "phase1_v3_summary.csv")
    n_strict_tot = int(res_json["n_strict"])
    n_st_tot = int(res_json["n_studies"])
    n_mixed = int(res_json["n_mixed_studies"])
    n_single_cls = int((~audit["is_mixed_class"]).sum())

    fig = plt.figure(figsize=(W_IN, h_in(182.0)))

    # Top row: Panel A (22 studies horizontal barplot)
    gs_top = fig.add_gridspec(1, 1, left=0.315, right=0.975, top=0.960, bottom=0.555)
    ax = fig.add_subplot(gs_top[0, 0])
    style_axes(ax, "x")
    df_s = audit.sort_values("n_samples", ascending=True).copy()
    y_pos = np.arange(len(df_s))
    ax.barh(y_pos, df_s["n_raw_samples"], color=PAL["raw"], height=0.72, label="Raw milk")
    ax.barh(y_pos, df_s["n_past_samples"], left=df_s["n_raw_samples"], color=PAL["past"], height=0.72, label="Pasteurized milk")
    ax.set_yticks(y_pos)
    labels = [
        f"{r['dataset_name']} ({'mixed' if r['is_mixed_class'] else 'single-class'})"
        for _, r in df_s.iterrows()
    ]
    yticklabels = ax.set_yticklabels(labels, fontsize=7.2)
    for lbl, (_, r) in zip(yticklabels, df_s.iterrows()):
        if r["is_mixed_class"]:
            lbl.set_fontweight("bold")
            lbl.set_color("#0F172A")
        else:
            lbl.set_color("#475569")
    for yi, (_, r) in zip(y_pos, df_s.iterrows()):
        ax.text(r["n_samples"] + 2.2, yi, f"{int(r['n_samples'])}", va="center", ha="left", fontsize=7.0, color="#334155")
    ax.set_xlim(0, df_s["n_samples"].max() * 1.14)
    ax.set_xlabel(f"Samples (N = {n_strict_tot}; {n_st_tot} studies, {n_mixed} mixed, {n_single_cls} single-class)", fontsize=8.0)
    ax.legend(loc="lower right", frameon=True, fontsize=7.5)
    panel_letter(ax, "A", x=-0.43, y=1.02)

    # Bottom row: Panel B (left) & Panel C (right)
    gs_bot = fig.add_gridspec(1, 2, width_ratios=[1.02, 1.12], wspace=0.40, left=0.145, right=0.975, top=0.425, bottom=0.105)

    ax_b = fig.add_subplot(gs_bot[0, 0])
    ct_raw = pd.crosstab(
        oof_lgo["technology_of_production"], oof_lgo["starter_culture"],
        values=oof_lgo["y_raw"], aggfunc="mean"
    )
    ct_n = pd.crosstab(oof_lgo["technology_of_production"], oof_lgo["starter_culture"])
    tech_ord = [t for t in ["Uncooked", "Semicooked", "Cooked_curd", "Pasta_filata", "__MISSING__"] if t in ct_raw.index]
    st_ord = [s for s in ["NWC", "Selected", "__MISSING__"] if s in ct_raw.columns]
    ct_raw = ct_raw.loc[tech_ord, st_ord]
    ct_n = ct_n.loc[tech_ord, st_ord]
    mat = ct_raw.to_numpy(dtype=float)

    im = ax_b.imshow(np.nan_to_num(mat, nan=0.5), cmap=HEAT_CMAP, vmin=0.0, vmax=1.0, aspect="auto")
    ax_b.set_xticks(np.arange(len(st_ord)))
    ax_b.set_xticklabels([s.replace("__MISSING__", "Unreported") for s in st_ord], fontsize=7.4)
    ax_b.set_yticks(np.arange(len(tech_ord)))
    ax_b.set_yticklabels([
        t.replace("__MISSING__", "Unreported").replace("Semicooked", "Semi-cooked").replace("_", " ")
        for t in tech_ord
    ], fontsize=7.4)
    for e in np.arange(-0.5, len(tech_ord) + 0.5, 1.0):
        ax_b.axhline(e, color="white", lw=1.6)
    for e in np.arange(-0.5, len(st_ord) + 0.5, 1.0):
        ax_b.axvline(e, color="white", lw=1.6)
    for sp in ax_b.spines.values():
        sp.set_visible(False)
    for i in range(len(tech_ord)):
        for j in range(len(st_ord)):
            n_val = int(ct_n.iloc[i, j])
            pct = mat[i, j] * 100.0
            col = "white" if (pct >= 78 or pct <= 18) else "#0F172A"
            ax_b.text(j, i, f"{pct:.0f}%\n(n={n_val})", ha="center", va="center", fontsize=7.1, color=col, fontweight="bold")
    ax_b.set_xlabel("Declared starter culture", fontsize=8.0)
    cbar = fig.colorbar(im, ax=ax_b, fraction=0.055, pad=0.04)
    cbar.set_label("Raw-milk proportion", fontsize=7.5)
    cbar.ax.tick_params(labelsize=7.1)
    panel_letter(ax_b, "B", x=-0.30, y=1.03)

    # Panel C
    ax_c = fig.add_subplot(gs_bot[0, 1])
    style_axes(ax_c, "y")
    tiers_show = [
        ("Tier1A_All6Mixed_Pooled5Fold", "within_study_auroc", "10 mixed\n(5-fold CV,\nws)"),
        ("Tier2B_LeaveLabGroupOut_WithinStudy6Mixed", "within_study_auroc", f"{N_LAB}-lab\nLGO\n(ws)"),
        ("Tier2A_SelectedNonCooked_LeaveLabOut", "within_study_auroc", "Selected\nnon-cook.\n(LGO)"),
        ("Tier2A_CompleteMetadata_LeaveLabOut", "within_study_auroc", "Complete\nmeta.\n(LGO)"),
        ("Tier2B_LeaveLabGroupOut_Pooled", "auroc", f"{N_LAB}-lab\nLGO\n(pooled)"),
    ]
    x = np.array([0.0, 1.05, 2.10, 3.15, 4.45])
    w = 0.25
    for mi, (mkey, mlbl, mcol) in enumerate([
        ("Gauge_Technical", "Sequencing-protocol benchmark", PAL["tech"]),
        ("Gauge_Metadata", "Recipe-only benchmark", PAL["meta"]),
        ("Bio_CLR_LogReg", "CLR logistic regression", PAL["clr"]),
    ]):
        vals = []
        for tkey, colname, _ in tiers_show:
            r = p1_sum[(p1_sum["tier"] == tkey) & (p1_sum["model"] == mkey)]
            vals.append(float(r[colname].iloc[0]) if len(r) else np.nan)
        bars = ax_c.bar(x + (mi - 1) * w, vals, width=w, color=mcol, label=mlbl, edgecolor="white", linewidth=0.5)
        for bi, (b, v) in enumerate(zip(bars, vals)):
            if np.isfinite(v):
                # Rotate 90° and show exact 0.746 vs 0.748 on tier 1 (or clean .2f separated cleanly vertically)
                txt = f"{v:.3f}" if bi == 1 and mi >= 1 else f"{v:.2f}"
                ax_c.text(b.get_x() + b.get_width() / 2, v + 0.014, txt, ha="center", va="bottom",
                          fontsize=7.0, rotation=90, fontweight="semibold", color="#1E293B", bbox=VAL_BOX)

    ax_c.axhline(0.50, ls="--", lw=1.0, color="#64748B")
    ax_c.axvline(3.80, ls=":", lw=1.2, color="#94A3B8")
    ax_c.set_ylim(0.0, 1.05)
    ax_c.set_yticks(AUROC_TICKS)
    ax_c.set_xticks(x)
    ax_c.set_xticklabels([t[2] for t in tiers_show], fontsize=7.0)
    ax_c.set_ylabel("AUROC", fontsize=8.0)
    ax_c.legend(loc="lower center", bbox_to_anchor=(0.48, 1.01), frameon=True, fontsize=7.0, ncol=1)
    panel_letter(ax_c, "C", x=-0.20, y=1.03)

    save_exact(fig, "F1_cohort_and_confounds")


# ---------------------------------------------------------------------------
# F2: Forest plot (A) + Permutation nulls (B), stacked in 2 full-width rows
# ---------------------------------------------------------------------------
def make_f2():
    deltas = pd.read_csv(RES_DIR / "phase1_v3_deltas.csv")
    perms = pd.read_csv(RES_DIR / "phase1_perm_null_200_v4.csv")
    side_perms = pd.read_csv(RES_DIR / "a_cond_perm_null_1000_v5.csv")
    res_json = json.loads((RES_DIR / "phase1_v3_results.json").read_text(encoding="utf-8"))
    side_sum = json.loads((RES_DIR / "side_a_v5_summary.json").read_text(encoding="utf-8"))

    fig = plt.figure(figsize=(W_IN, h_in(202.0)))

    # Top row: Panel A (Forest plot)
    gs_a = fig.add_gridspec(1, 1, left=0.385, right=0.975, top=0.965, bottom=0.515)
    ax = fig.add_subplot(gs_a[0, 0])
    style_axes(ax, "x")
    order_tiers = [
        ("Tier1A_Mixed_UNINA_SM_2025", "Within-study CV: UNINA_SM_2025", "conf"),
        ("Tier1A_Mixed_DeFilippisF_xxxx", "Within-study CV: DeFilippisF_xxxx", "conf"),
        ("Tier1A_Mixed_WolfeBE_2014", "Within-study CV: WolfeBE_2014", "conf"),
        ("Tier1B_UNINA_to_NonUNINA_WithinStudy", "UNINA \u2192 other labs (within-study)", "conf"),
        ("Tier1B_NonUNINA_to_UNINA_WithinStudy", "Other labs \u2192 UNINA (within-study)", "conf"),
        ("Tier2B_LeaveLabGroupOut_WithinStudy6Mixed", f"{N_LAB}-lab LGO within-study (10 mixed)", "conf"),
        ("Tier2B_LeaveLabGroupOut_Pooled", f"{N_LAB}-lab LGO pooled (inflated)", "ref"),
    ]
    _lab_d = deltas[(deltas["combined_model"] == "Combined_Stack_CLR_Meta") & deltas["tier"].str.startswith("Tier2B_LeaveLabOut_Lab_")]
    _lab_d = _lab_d.sort_values("delta_auroc", ascending=False)
    for _t in _lab_d["tier"]:
        _g = _t.replace("Tier2B_LeaveLabOut_Lab_", "")
        order_tiers.append((_t, "  Held-out lab: " + LAB_NAME_F2.get(_g, _g), "lab"))
    sub = deltas[deltas["combined_model"] == "Combined_Stack_CLR_Meta"].set_index("tier")
    re_labs = res_json["re_meta_analysis"]["RE_LGO_MixedLabs"]
    re_studies = res_json["re_meta_analysis"]["RE_LGO_6Mixed"]

    rows_plot = []
    for tkey, tlbl, grp in order_tiers:
        if tkey in sub.index:
            r = sub.loc[tkey]
            rows_plot.append((
                tlbl, float(r["delta_auroc"]), float(r["ci_low"]), float(r["ci_high"]),
                grp, r.get("p_holm_primary", np.nan)
            ))
    rows_plot.append((
        f"RE HKSJ ({int(re_labs['k_studies'])} mixed labs, I\u00b2 = {re_labs['I2_pct']:.1f}%)",
        float(re_labs["re_est"]), float(re_labs["ci_hksj_low"]), float(re_labs["ci_hksj_high"]),
        "re", float(re_labs["p_hksj"])
    ))
    rows_plot.append((
        f"RE HKSJ ({int(re_studies['k_studies'])} mixed studies, I\u00b2 = {re_studies['I2_pct']:.1f}%)",
        float(re_studies["re_est"]), float(re_studies["ci_hksj_low"]), float(re_studies["ci_hksj_high"]),
        "re", float(re_studies["p_hksj"])
    ))

    y = np.arange(len(rows_plot))[::-1]
    ax.axvline(0.0, ls="--", lw=1.0, color="#475569")
    _n_lab_rows = sum(1 for r in rows_plot if r[4] == "lab")
    for div_y in [y[5] - 0.5, y[6] - 0.5, y[6 + _n_lab_rows] - 0.5]:
        ax.axhline(div_y, color="#CBD5E1", lw=0.8, ls="-")

    for yi, (lbl, est, lo, hi, grp, pval) in zip(y, rows_plot):
        col = PAL["comb"] if grp == "conf" else (PAL["warn"] if grp == "re" else (PAL["meta"] if grp == "ref" else PAL["clr"]))
        marker = "D" if grp == "re" else ("s" if grp == "conf" else "o")
        ax.errorbar(
            est, yi, xerr=[[max(0, est - lo)], [max(0, hi - est)]],
            fmt=marker, color=col, capsize=2.8, ms=4.8, lw=1.4
        )
        if grp == "conf" and pd.notna(pval):
            ann = f"{est:+.3f} (Holm p={pval:.3f})"
        elif grp == "re":
            ann = f"{est:+.3f} (HKSJ p={pval:.3f})"
        else:
            ann = f"{est:+.3f}"
        ax.text(0.53, yi, ann, va="center", ha="left", fontsize=7.0, color=col,
                fontweight="semibold" if grp in ("conf", "re") else "normal")

    ax.set_yticks(y)
    ax.set_yticklabels([r[0] for r in rows_plot], fontsize=7.2)
    ax.set_xlabel("\u0394AUROC: learned stacking \u2212 recipe-only model (95% CI)", fontsize=8.0)
    ax.set_xlim(-0.46, 1.06)
    ax.set_ylim(-0.75, len(rows_plot) - 0.35)
    # Footnote placed cleanly below x-axis label without intersecting bars or axes
    fig.text(0.025, 0.452, "*Starter culture unreported (recipe AUROC 0.50 when both tech & starter missing).",
             fontsize=7.0, color="#475569")
    panel_letter(ax, "A", x=-0.59, y=1.015)

    # Bottom row: Panel B (Permutation density nulls)
    gs_b = fig.add_gridspec(1, 1, left=0.105, right=0.975, top=0.335, bottom=0.068)
    ax_b = fig.add_subplot(gs_b[0, 0])
    style_axes(ax_b, "y")
    ps = res_json["permutation_summary"]
    cond_ws = side_sum["cond_perm"]["within_study"]
    bins = np.linspace(0.35, 0.90, 32)
    ax_b.hist(perms["Bio_CLR_LogReg_within_study_auroc"], bins=bins, density=True, alpha=0.60, color=PAL["clr"],
              edgecolor="white", linewidth=0.4,
              label=f"Unconditional within-study null (200 perms; mean {ps['Bio_CLR_within_study_null_mean']:.3f})")
    ax_b.hist(side_perms["within_study"], bins=bins, density=True, alpha=0.62, color=PAL["dl_erm"],
              edgecolor="white", linewidth=0.4,
              label=f"Recipe-matched within-study null (1,000 perms; mean {cond_ws['null_mean']:.3f})")
    ax_b.hist(perms["Bio_CLR_LogReg_pooled_auroc"], bins=bins, density=True, alpha=0.58, color=PAL["warn"],
              edgecolor="white", linewidth=0.4,
              label=f"Unconditional pooled null (200 perms; mean {ps['Bio_CLR_pooled_null_mean']:.3f})")

    ws_obs = ps["Bio_CLR_within_study_auroc_obs_matched_fixedC"]
    ws_p = ps["Bio_CLR_within_study_auroc_p_perm_matched"]
    pl_obs = ps["Bio_CLR_pooled_auroc_obs_matched_fixedC"]
    pl_p = ps["Bio_CLR_pooled_auroc_p_perm_matched"]

    ax_b.axvline(ws_obs, color=PAL["past"], ls="-", lw=2.0,
                 label=f"Observed within-study = {ws_obs:.3f} (uncond. p={ws_p:.3f}; recipe p={cond_ws['p']:.3f})")
    ax_b.axvline(pl_obs, color="#7B241C", ls="--", lw=2.0,
                 label=f"Observed pooled = {pl_obs:.3f} (uncond. p={pl_p:.3f}; recipe p={side_sum['cond_perm']['pooled']['p']:.3f})")
    ax_b.axvline(0.50, color="#64748B", ls=":", lw=1.0)
    ax_b.set_ylim(0, 16.0)
    ax_b.annotate("", xy=(ps["Bio_CLR_pooled_null_mean"], 13.3), xytext=(ps["Bio_CLR_within_study_null_mean"], 13.3),
                  arrowprops={"arrowstyle": "<->", "color": "#334155", "lw": 1.1})
    ax_b.text((ps["Bio_CLR_pooled_null_mean"] + ps["Bio_CLR_within_study_null_mean"]) / 2, 13.8,
              f"+{ps['Bio_CLR_pooled_null_mean'] - ps['Bio_CLR_within_study_null_mean']:.3f} pooled inflation",
              ha="center", va="bottom", fontsize=7.2, color="#1E293B", fontweight="semibold")
    ax_b.set_xlabel("LGO AUROC of CLR logistic regression (fixed C = 0.05)", fontsize=8.0)
    ax_b.set_ylabel("Density", fontsize=8.0)
    ax_b.legend(loc="lower center", bbox_to_anchor=(0.50, 1.02), frameon=True, fontsize=7.0, ncol=1)
    panel_letter(ax_b, "B", x=-0.10, y=1.04)

    save_exact(fig, "F2_within_study_and_re_forest")


# ---------------------------------------------------------------------------
# F3: Model-family parity (A top) + Sensitivity controls (B) & Lab heterogeneity (C)
# ---------------------------------------------------------------------------
def make_f3():
    p1_sum = pd.read_csv(RES_DIR / "phase1_v3_summary.csv")

    def get_p1(tier, model, col="within_study_auroc"):
        r = p1_sum[(p1_sum["tier"] == tier) & (p1_sum["model"] == model)]
        return float(r[col].iloc[0])

    H3_MM = 184.0  # was 176 mm; the extra 8 mm sit below panels B and C
    def fy(f, h0=176.0):  # figure fraction on the 176-mm layout -> same distance from the top edge
        return 1.0 - (1.0 - f) * h0 / H3_MM
    fig = plt.figure(figsize=(W_IN, h_in(H3_MM)))

    # Top row: Panel A (12 model bars)
    gs_a = fig.add_gridspec(1, 1, left=0.10, right=0.975, top=fy(0.955), bottom=fy(0.615))
    ax_a = fig.add_subplot(gs_a[0, 0])
    style_axes(ax_a, "y")
    tier_ws = "Tier2B_LeaveLabGroupOut_WithinStudy6Mixed"
    items_a = [
        ("Protocol", get_p1(tier_ws, "Gauge_Technical"), PAL["tech"], 0.0),
        ("Recipe", get_p1(tier_ws, "Gauge_Metadata"), PAL["meta"], 1.0),
        ("CLR LogReg", get_p1(tier_ws, "Bio_CLR_LogReg"), PAL["clr"], 2.35),
        ("PA LogReg", get_p1(tier_ws, "Bio_PA_LogReg"), PAL["pa"], 3.35),
        ("RF", get_p1(tier_ws, "Bio_RF"), PAL["tree"], 4.35),
        ("HGB", get_p1(tier_ws, "Bio_HGB"), PAL["tree"], 5.35),
        ("XGB", get_p1(tier_ws, "Bio_XGB"), PAL["tree"], 6.35),
        ("LGBM", get_p1(tier_ws, "Bio_LGBM"), PAL["tree"], 7.35),
        ("Concat", get_p1(tier_ws, "Combined_CLR_Concat_Meta"), PAL["concat"], 8.70),
        ("Equal-wt", get_p1(tier_ws, "Combined_EqualLogit_CLR_Meta"), PAL["eq"], 9.70),
        ("Stack", get_p1(tier_ws, "Combined_Stack_CLR_Meta"), PAL["comb"], 10.70),
        ("Mixed stack", get_p1(tier_ws, "Combined_StackMixedOnly_CLR_Meta"), PAL["mix_stack"], 11.70),
    ]
    xs_a = [it[3] for it in items_a]
    vals_a = [it[1] for it in items_a]
    cols_a = [it[2] for it in items_a]
    bars = ax_a.bar(xs_a, vals_a, width=0.68, color=cols_a, edgecolor="white", linewidth=0.5)
    for b, v in zip(bars, vals_a):
        ax_a.text(b.get_x() + b.get_width() / 2, v + 0.012, f"{v:.3f}", ha="center", va="bottom",
                  fontsize=7.05, rotation=90, fontweight="semibold", color="#1E293B", bbox=VAL_BOX)
    ax_a.axvline(1.675, ls=":", lw=1.0, color="#94A3B8")
    ax_a.axvline(8.025, ls=":", lw=1.0, color="#94A3B8")
    ax_a.axhline(0.50, ls="--", lw=1.0, color="#64748B")
    ax_a.set_ylim(0.0, 1.05)
    ax_a.set_yticks(AUROC_TICKS)
    ax_a.set_xticks(xs_a)
    ax_a.set_xticklabels([it[0] for it in items_a], fontsize=7.2, rotation=32, ha="right")
    ax_a.set_ylabel(f"{N_LAB}-lab LGO within-study AUROC", fontsize=7.8)
    panel_letter(ax_a, "A", x=-0.095, y=1.02)

    # Bottom row: B (left) + C (right)
    gs_bc = fig.add_gridspec(1, 2, width_ratios=[0.95, 1.25], wspace=0.26, left=0.10, right=0.975, top=fy(0.450), bottom=fy(0.135))

    ax_b = fig.add_subplot(gs_bc[0, 0])
    style_axes(ax_b, "y")
    sens_items = [
        ("CLR (pool)", get_p1("Tier2B_LeaveLabGroupOut_Pooled", "Bio_CLR_LogReg", "auroc"), PAL["clr"]),
        ("Mask CLR (pool)", get_p1("Tier2B_LeaveLabGroupOut_Pooled", "Ctrl_StarterMasked_CLR", "auroc"), PAL["comb"]),
        ("Mask PA (pool)", get_p1("Tier2B_LeaveLabGroupOut_Pooled", "Ctrl_StarterMasked_PA", "auroc"), PAL["pa"]),
        ("Cent. CLR (pool)", get_p1("Tier2B_LeaveLabGroupOut_Pooled", "Sens_Bio_CLR_TestCentered", "auroc"), PAL["meta"]),
        ("CLR (ws)", get_p1("Tier2B_LeaveLabGroupOut_Pooled", "Bio_CLR_LogReg", "within_study_auroc"), PAL["clr"]),
        ("Mask CLR (ws)", get_p1("Tier2B_LeaveLabGroupOut_Pooled", "Ctrl_StarterMasked_CLR", "within_study_auroc"), PAL["comb"]),
        ("Mask PA (ws)", get_p1("Tier2B_LeaveLabGroupOut_Pooled", "Ctrl_StarterMasked_PA", "within_study_auroc"), PAL["pa"]),
        ("Cent. CLR (ws)", get_p1("Tier2B_LeaveLabGroupOut_Pooled", "Sens_Bio_CLR_TestCentered", "within_study_auroc"), PAL["meta"]),
    ]
    xs_b = np.array([0, 1, 2, 3, 4.35, 5.35, 6.35, 7.35])
    bs_b = ax_b.bar(xs_b, [s[1] for s in sens_items], color=[s[2] for s in sens_items], width=0.66, edgecolor="white", linewidth=0.5)
    for bb in bs_b:
        ax_b.text(bb.get_x() + bb.get_width() / 2, bb.get_height() + 0.012, f"{bb.get_height():.3f}",
                  ha="center", va="bottom", fontsize=7.05, rotation=90, fontweight="semibold", color="#1E293B", bbox=VAL_BOX)
    ax_b.axhline(0.50, ls="--", lw=1.0, color="#64748B")
    ax_b.axvline(3.675, ls=":", lw=1.1, color="#94A3B8")
    ax_b.set_ylim(0.0, 1.05)
    ax_b.set_yticks(AUROC_TICKS)
    ax_b.set_xticks(xs_b)
    ax_b.set_xticklabels([s[0] for s in sens_items], fontsize=7.05, rotation=52, ha="right")
    ax_b.set_ylabel("LGO AUROC", fontsize=7.8)
    panel_letter(ax_b, "B", x=-0.22, y=1.03)

    ax_c = fig.add_subplot(gs_bc[0, 1])
    style_axes(ax_c, "y")
    _labs = p1_sum[(p1_sum["model"] == "Bio_CLR_LogReg") & p1_sum["tier"].str.startswith("Tier2B_LeaveLabOut_Lab_")]
    _labs = _labs.sort_values("within_study_auroc", ascending=False)
    lab_order = []
    for _, _r in _labs.iterrows():
        _g = _r["tier"].replace("Tier2B_LeaveLabOut_Lab_", "")
        lab_order.append((_r["tier"], f"{LAB_NAME_F3.get(_g, _g)} ({int(_r['n_products'])} keys)"))
    xc = np.arange(len(lab_order))
    bw = 0.25
    for mi, (mkey, mlbl, mcol) in enumerate([
        ("Gauge_Metadata", "Recipe-only", PAL["meta"]),
        ("Bio_CLR_LogReg", "CLR logistic regression", PAL["clr"]),
        ("Combined_Stack_CLR_Meta", "Learned stacking", PAL["comb"]),
    ]):
        vals = [get_p1(tk, mkey, "within_study_auroc") for tk, _ in lab_order]
        bars = ax_c.bar(xc + (mi - 1) * bw, vals, width=bw, color=mcol, label=mlbl, edgecolor="white", linewidth=0.5)
        for b, v in zip(bars, vals):
            ax_c.text(b.get_x() + b.get_width() / 2, v + 0.014, f"{v:.2f}", ha="center", va="bottom",
                      fontsize=7.05, rotation=90, fontweight="semibold", color="#1E293B", bbox=VAL_BOX)
    ax_c.axhline(0.50, ls="--", lw=1.0, color="#64748B")
    ax_c.set_ylim(0.0, 1.12)
    ax_c.set_yticks(AUROC_TICKS)
    ax_c.set_xticks(xc)
    ax_c.set_xticklabels([l[1] for l in lab_order], fontsize=7.05, rotation=45, ha="right")
    ax_c.set_ylabel("Held-out lab within-study AUROC", fontsize=7.8)
    ax_c.legend(loc="lower center", bbox_to_anchor=(0.50, 1.015), frameon=True, fontsize=7.0, ncol=3, columnspacing=0.8)
    panel_letter(ax_c, "C", x=-0.16, y=1.03)

    save_exact(fig, "F3_model_parity_and_heterogeneity")


# ---------------------------------------------------------------------------
# F4: Conformal coverage (A top), Operating curve (B bot-left), PDO calls (C bot-right)
# ---------------------------------------------------------------------------
def make_f4():
    c1 = pd.read_csv(RES_DIR / "phase1_conformal_v3.csv")
    fac = pd.read_csv(RES_DIR / "phase1_facoltative_v3.csv")

    fig = plt.figure(figsize=(W_IN, h_in(176.0)))

    # Top row: Panel A (7 splits x 3 bars)
    gs_a = fig.add_gridspec(1, 1, left=0.10, right=0.975, top=0.905, bottom=0.585)
    ax = fig.add_subplot(gs_a[0, 0])
    style_axes(ax, "y")
    sub = c1[(c1["alpha"] == 0.10) & (c1["model"] == "Bio_CLR_LogReg")].copy()
    splits_ord = [
        ("Exchangeable_InUNINA_5Seed", "Within\nUNINA"),
        ("LabShift_UNINA_to_NonUNINA_Mixed", "UNINA \u2192\nothers (mix)"),
        ("LabShift_NonUNINA_to_UNINA_Mixed", "Others \u2192\nUNINA (mix)"),
        ("TechShift_Uncooked", "Uncooked\nheld out"),
        ("TechShift_Semicooked", "Semi-cooked\nheld out"),
        ("TechShift_Cooked_curd", "Cooked curd\nheld out"),
        ("TechShift_Pasta_filata", "Pasta filata\nheld out"),
    ]
    sub = sub.set_index("split").reindex([s[0] for s in splits_ord]).dropna(how="all")
    x = np.arange(len(sub))
    w = 0.25
    ax.bar(x - w, sub["cov_overall"], width=w, color=PAL["overall"], label="Overall", edgecolor="white", linewidth=0.4)
    ax.bar(x, sub["cov_raw"], width=w, color=PAL["raw"], label="Raw milk", edgecolor="white", linewidth=0.4)
    ax.bar(x + w, sub["cov_past"], width=w, color=PAL["past"], label="Pasteurized milk", edgecolor="white", linewidth=0.4)
    ax.axhline(0.90, ls="--", lw=1.2, color="#0F172A", label="Target 0.90")
    ax.set_ylim(0.0, 1.08)
    ax.set_xticks(x)
    ax.set_xticklabels([dict(splits_ord)[k] for k in sub.index], fontsize=7.2)
    ax.set_ylabel("Empirical coverage (\u03b1 = 0.10, fixed CLR)", fontsize=7.8)
    ax.legend(loc="lower center", bbox_to_anchor=(0.50, 1.02), frameon=True, fontsize=7.2, ncol=4)
    panel_letter(ax, "A", x=-0.095, y=1.05)

    # Bottom row: B (left) & C (right)
    gs_bc = fig.add_gridspec(1, 2, width_ratios=[1.12, 0.98], wspace=0.28, left=0.10, right=0.975, top=0.415, bottom=0.095)

    ax_b = fig.add_subplot(gs_bc[0, 0])
    style_axes(ax_b, "both")
    sub2 = c1[c1["alpha"] == 0.10].copy()
    for mname, col, mk, mlbl in [
        ("Bio_CLR_LogReg", PAL["clr"], "o", "CLR logistic regression"),
        ("Combined_Stack_CLR_Meta", PAL["comb"], "s", "Learned stacking"),
    ]:
        sm = sub2[sub2["model"] == mname]
        ax_b.scatter(sm["abstain_rate"] * 100, sm["singleton_acc"] * 100, c=col, marker=mk, s=46, alpha=0.88,
                     edgecolors="white", linewidths=0.5, label=mlbl)

    label_offsets = {
        ("Bio_CLR_LogReg", "Exchangeable_InUNINA_5Seed"): ("Within UNINA (CLR)", (24.0, 67.5), "left"),
        ("Bio_CLR_LogReg", "LabShift_UNINA_to_NonUNINA_Mixed"): ("UNINA\u2192others mixed (CLR)", (13.0, 52.5), "left"),
        ("Bio_CLR_LogReg", "TechShift_Pasta_filata"): ("Pasta filata (CLR)", (0.5, 97.5), "left"),
        ("Bio_CLR_LogReg", "TechShift_Cooked_curd"): ("Cooked curd (CLR)", (31.0, 99.0), "left"),
        ("Combined_Stack_CLR_Meta", "LabShift_UNINA_to_NonUNINA_All"): ("UNINA\u2192others all (stack)", (18.5, 79.5), "left"),
        ("Combined_Stack_CLR_Meta", "Exchangeable_InUNINA_5Seed"): ("Within UNINA (stack)", (31.0, 87.5), "left"),
    }
    if N_LAB != 18:  # label positions for the v8 primary analysis (run F values)
        label_offsets = {
            ("Bio_CLR_LogReg", "Exchangeable_InUNINA_5Seed"): ("Within UNINA (CLR)", (41.0, 69.5), "left"),
            ("Bio_CLR_LogReg", "LabShift_UNINA_to_NonUNINA_Mixed"): ("UNINA\u2192others mixed (CLR)", (2.0, 51.8), "left"),
            ("Bio_CLR_LogReg", "TechShift_Pasta_filata"): ("Pasta filata (CLR)", (39.0, 92.5), "left"),
            ("Bio_CLR_LogReg", "TechShift_Cooked_curd"): ("Cooked curd (CLR)", (39.0, 101.0), "left"),
            ("Combined_Stack_CLR_Meta", "LabShift_UNINA_to_NonUNINA_All"): ("UNINA\u2192others all (stack)", (41.0, 61.5), "left"),
            ("Combined_Stack_CLR_Meta", "Exchangeable_InUNINA_5Seed"): ("Within UNINA (stack)", (41.0, 80.5), "left"),
        }
    for (mname, sname), (txt, xy_txt, ha) in label_offsets.items():
        row = sub2[(sub2["model"] == mname) & (sub2["split"] == sname)]
        if len(row):
            xv = float(row["abstain_rate"].iloc[0]) * 100
            yv = float(row["singleton_acc"].iloc[0]) * 100
            ax_b.annotate(txt, (xv, yv), xytext=xy_txt, fontsize=7.0, ha=ha, color="#1E293B",
                          arrowprops={"arrowstyle": "-", "lw": 0.7, "color": "#64748B"})

    ax_b.set_xlabel("No-call rate (%)", fontsize=7.8)
    ax_b.set_ylabel("Accuracy of single-label calls (%)", fontsize=7.8)
    ax_b.set_xlim(-3, 58 if N_LAB == 18 else 64)
    ax_b.set_ylim(50, 104)
    ax_b.legend(loc="lower center", bbox_to_anchor=(0.50, 1.02), frameon=True, fontsize=7.0, ncol=1)
    panel_letter(ax_b, "B", x=-0.18, y=1.06)

    ax_c = fig.add_subplot(gs_bc[0, 1])
    style_axes(ax_c, "y")
    fac["group_lbl"] = np.where(
        fac["provenance"] == "Unseen_Study_PDO",
        "Unseen PDO\nDecadtH_2024\n(n=19)",
        np.where(
            fac["milk_processing"] == "Raw",
            "LGO PDO\nraw-declared\n(n=103)",
            "LGO PDO\npast.-declared\n(n=78)"
        )
    )
    ct = pd.crosstab(fac["group_lbl"], fac["conformal_decision_90_CLR"], normalize="index") * 100.0
    cols_use = ["CERTIFY_RAW", "ABSTAIN", "CERTIFY_PAST"]
    for col in cols_use:
        if col not in ct.columns:
            ct[col] = 0.0
    ct = ct[cols_use]
    g_ord = ["LGO PDO\nraw-declared\n(n=103)", "LGO PDO\npast.-declared\n(n=78)", "Unseen PDO\nDecadtH_2024\n(n=19)"]
    ct = ct.loc[g_ord]
    bottom = np.zeros(len(ct))
    dec_meta = {
        "CERTIFY_RAW": ("Raw-milk call", PAL["raw"], "white"),
        "ABSTAIN": ("No call", PAL["abstain"], "#1E293B"),
        "CERTIFY_PAST": ("Past.-milk call", PAL["past"], "white"),
    }
    for col in cols_use:
        lbl, bcol, tcol = dec_meta[col]
        vals = ct[col].to_numpy()
        ax_c.bar(np.arange(len(ct)), vals, bottom=bottom, width=0.56, color=bcol, label=lbl, edgecolor="white", linewidth=0.6)
        for xi, v in enumerate(vals):
            if v >= 2.0:
                ax_c.text(xi, bottom[xi] + v / 2, f"{v:.0f}%", ha="center", va="center", fontsize=7.4, fontweight="bold", color=tcol)
        bottom += vals
    ax_c.set_xticks(np.arange(len(ct)))
    ax_c.set_xticklabels(g_ord, fontsize=7.2)
    ax_c.set_ylim(0, 106)
    ax_c.set_ylabel("Share of samples (%)", fontsize=7.8)
    ax_c.legend(loc="lower center", bbox_to_anchor=(0.50, 1.02), frameon=True, fontsize=7.0, ncol=2)
    panel_letter(ax_c, "C", x=-0.18, y=1.06)

    save_exact(fig, "F4_conformal_lab_shift")


# ---------------------------------------------------------------------------
# F5: Guild SHAP (A), Top 16 SHAP SGBs (B), Same-recipe cells (C) in 3 rows
# ---------------------------------------------------------------------------
def make_f5():
    top_df = pd.read_csv(RES_DIR / "phase1_top_sgbs_v3.csv")
    guild_df = pd.read_csv(RES_DIR / "phase1_guild_summary_v3.csv")
    side_t = pd.read_csv(RES_DIR / "a_taxa_within_cell_v5.csv")
    cells_df = pd.read_csv(RES_DIR / "a_cells_pair_counts_v5.csv")
    res_json = json.loads((RES_DIR / "phase1_v3_results.json").read_text(encoding="utf-8"))
    n_lgo = int(res_json["n_lab_groups"])
    n_mix_st = int(res_json["n_mixed_studies"])

    fig = plt.figure(figsize=(W_IN, h_in(220.0)))
    gs = fig.add_gridspec(
        3, 1,
        height_ratios=[0.90, 1.85, 1.25],
        hspace=0.38,
        left=0.35, right=0.975, top=0.975, bottom=0.052,
    )

    # Panel A: Summed SHAP by dairy guild
    ax = fig.add_subplot(gs[0, 0])
    style_axes(ax, "x")
    guild_plain = {
        "Other": "Other (ungrouped)",
        "Psychrotrophs_Enterobacterales": "Psychrotrophs & Enterobacterales",
        "NSLAB": "NSLAB",
        "Rind_Smear_Halotolerant": "Rind/smear halotolerant",
        "Starters": "Starters",
        "Staphylococci": "Staphylococci",
    }
    gd = guild_df.sort_values("sum_exact_linear_shap", ascending=True).copy()
    y_g = np.arange(len(gd))
    ax.barh(y_g, gd["sum_exact_linear_shap"], color=PAL["clr"], height=0.64)
    for yi, (_, r) in enumerate(gd.iterrows()):
        kr = int(r["n_kit_risk_sgbs"])
        tag = f"n={int(r['n_sgbs'])} ({kr} kit-risk)" if kr > 0 else f"n={int(r['n_sgbs'])}"
        ax.text(r["sum_exact_linear_shap"] + 0.16, yi, tag, va="center", fontsize=7.2, color="#1E293B")
    ax.set_yticks(y_g)
    ax.set_yticklabels([guild_plain.get(g, g) for g in gd["guild"]], fontsize=7.4)
    ax.set_xlabel("Sum of mean absolute linear SHAP values (log-odds scale)", fontsize=7.8)
    ax.set_xlim(0, gd["sum_exact_linear_shap"].max() * 1.38)
    panel_letter(ax, "A", x=-0.50, y=1.02)

    # Panel B: Top 16 SHAP SGBs (18-fold LGO, n/10 mixed studies)
    ax_b = fig.add_subplot(gs[1, 0])
    style_axes(ax_b, "x")
    t16 = top_df.head(16).iloc[::-1].copy().reset_index(drop=True)
    y_t = np.arange(len(t16))
    # colors give the sign of the conditional CLR coefficient for the raw class, not prevalence enrichment
    cols_t = [PAL["raw"] if r["lgo_coef_mean"] > 0 else PAL["past"] for _, r in t16.iterrows()]
    ax_b.barh(y_t, t16["lgo_coef_mean"], xerr=t16["lgo_coef_std"], color=cols_t, height=0.66, capsize=2.2, alpha=0.92,
              error_kw={"elinewidth": 1.0, "ecolor": "#334155"})
    ax_b.axvline(0.0, color="#1E293B", lw=1.0)
    sp_labels = []
    for yi, r in t16.iterrows():
        sp_tex = fmt_species_tex(r["species"])
        tag = " (starter)" if bool(r["is_starter_masked_ctrl"]) else ""
        sp_labels.append(f"{sp_tex}{tag}")
        c_mix = int(r["mixed_studies_raw_gt_past"]) if r["lgo_coef_mean"] > 0 else int(r["mixed_studies_past_gt_raw"])
        x_txt = r["lgo_coef_mean"] + (r["lgo_coef_std"] + 0.025 if r["lgo_coef_mean"] >= 0 else -(r["lgo_coef_std"] + 0.025))
        ha = "left" if r["lgo_coef_mean"] >= 0 else "right"
        ax_b.text(x_txt, yi, f"{c_mix}/{n_mix_st}", va="center", ha=ha, fontsize=7.0, color="#1E293B")
    ax_b.set_yticks(y_t)
    ax_b.set_yticklabels(sp_labels, fontsize=7.2)
    ax_b.set_xlabel(f"Mean CLR coefficient across {n_lgo} LGO folds (\u00b1SD)", fontsize=7.8)
    _lo = float((t16["lgo_coef_mean"] - t16["lgo_coef_std"]).min()); _hi = float((t16["lgo_coef_mean"] + t16["lgo_coef_std"]).max())
    ax_b.set_xlim(min(-0.25, _lo - 0.14), max(0.30, _hi + 0.16))
    legend_handles = [
        Patch(facecolor=PAL["raw"], label="Positive CLR coefficient (raw class)"),
        Patch(facecolor=PAL["past"], label="Negative CLR coefficient"),
    ]
    ax_b.legend(handles=legend_handles, loc="lower center", bbox_to_anchor=(0.50, 1.015), frameon=True, fontsize=7.2, ncol=2)
    panel_letter(ax_b, "B", x=-0.50, y=1.02)

    # Panel C: Same-recipe-cell prevalence shifts across 14 cells (2,901 pairs)
    ax_c = fig.add_subplot(gs[2, 0])
    style_axes(ax_c, "x")
    st_present = side_t[side_t["units_present"] > 0].sort_values("diff_pairweighted_all", ascending=True).copy().reset_index(drop=True)
    y_c = np.arange(len(st_present))
    cols_c = [PAL["raw"] if v > 0 else (PAL["past"] if v < 0 else "#64748B") for v in st_present["diff_pairweighted_all"]]
    ax_c.barh(y_c, st_present["diff_pairweighted_all"], color=cols_c, height=0.64, edgecolor="white", linewidth=0.4)
    ax_c.axvline(0.0, color="#1E293B", lw=1.0)
    for yi, r in st_present.iterrows():
        v = float(r["diff_pairweighted_all"])
        rg, pg = int(r["cells_raw_gt_past"]), int(r["cells_past_gt_raw"])
        x_t = (v + 0.020) if v >= 0 else 0.020
        ax_c.text(x_t, yi, f"{v:+.3f} ({rg}/{pg})", va="center", ha="left", fontsize=7.0, color="#1E293B")
    ax_c.set_yticks(y_c)
    ax_c.set_yticklabels([r["species"].replace("_", " ") for _, r in st_present.iterrows()], fontsize=7.2, fontstyle="italic")
    ax_c.set_xlim(-0.18, 0.84)
    n_prod_pairs = int((cells_df["n_raw_prod"] * cells_df["n_past_prod"]).sum())
    ax_c.set_xlabel(f"Product-pair-weighted prevalence difference (raw \u2212 past.; 14 matched cells, {n_prod_pairs:,} product pairs)", fontsize=7.6)
    panel_letter(ax_c, "C", x=-0.50, y=1.02)

    save_exact(fig, "F5_dairy_guilds_and_biomarkers")


def main():
    make_f1()
    make_f2()
    make_f3()
    make_f4()
    make_f5()
    print(f"Rebuilt F1-F5 at exact {W_MM} mm (600-DPI PNG + Type-42 PDF) in {FIG_DIR}")


if __name__ == "__main__":
    main()
