#!/usr/bin/env python3
"""
Generate publication-grade Figures (F1-F5, 300-DPI PNG + vector PDF) and clean
Supplementary Tables (T1-T4, CSV + MD) for PAPER_v7_REWRITE strictly from the
expanded v5 outputs in H:\\Amin_gouda\\results_v5\\.
"""

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Patch
import numpy as np
import pandas as pd


plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.2,
    "axes.titlesize": 10.2,
    "axes.titleweight": "bold",
    "axes.titlepad": 8.0,
    "axes.labelsize": 9.0,
    "axes.labelcolor": "#1E293B",
    "xtick.labelsize": 8.0,
    "ytick.labelsize": 8.0,
    "xtick.color": "#334155",
    "ytick.color": "#334155",
    "legend.fontsize": 7.6,
    "legend.framealpha": 0.94,
    "legend.edgecolor": "#CBD5E1",
    "axes.edgecolor": "#475569",
    "axes.linewidth": 0.8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "savefig.facecolor": "white",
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


def save_fig(fig, out_dir: Path, stem: str):
    fig.savefig(out_dir / f"{stem}.png", dpi=300, bbox_inches="tight", pad_inches=0.14)
    fig.savefig(out_dir / f"{stem}.pdf", bbox_inches="tight", pad_inches=0.14)
    plt.close(fig)


def style_axes(ax, grid_axis="y"):
    ax.set_axisbelow(True)
    if grid_axis in ("x", "y", "both"):
        ax.grid(axis=grid_axis, color=PAL["grid"], linestyle=":", linewidth=0.7, alpha=0.7)


def make_f1_cohort_and_confounds(results_dir: Path, fig_dir: Path):
    audit = pd.read_csv(results_dir / "study_label_audit_20studies.csv")
    res_json = json.loads((results_dir / "phase1_v3_results.json").read_text(encoding="utf-8"))
    oof_lgo = pd.read_csv(results_dir / "oof" / "oof_Tier2B_LGO.csv")
    p1_sum = pd.read_csv(results_dir / "phase1_v3_summary.csv")
    n_strict_tot = int(res_json["n_strict"])
    n_st_tot = int(res_json["n_studies"])
    n_mixed = int(res_json["n_mixed_studies"])
    n_single_cls = int((~audit["is_mixed_class"]).sum())

    fig, axes = plt.subplots(
        1, 3, figsize=(16.8, 6.0),
        gridspec_kw={"width_ratios": [1.26, 1.02, 1.24], "wspace": 0.36}
    )

    # Panel A: 22-study composition (mixed studies in bold)
    ax = axes[0]
    style_axes(ax, "x")
    df_s = audit.sort_values("n_samples", ascending=True).copy()
    y_pos = np.arange(len(df_s))
    ax.barh(y_pos, df_s["n_raw_samples"], color=PAL["raw"], height=0.74, label="Raw milk")
    ax.barh(y_pos, df_s["n_past_samples"], left=df_s["n_raw_samples"], color=PAL["past"], height=0.74, label="Pasteurized milk")
    ax.set_yticks(y_pos)
    labels = [
        f"{r['dataset_name']} ({'mixed' if r['is_mixed_class'] else 'single-class'})"
        for _, r in df_s.iterrows()
    ]
    yticklabels = ax.set_yticklabels(labels, fontsize=7.3)
    for lbl, (_, r) in zip(yticklabels, df_s.iterrows()):
        if r["is_mixed_class"]:
            lbl.set_fontweight("bold")
            lbl.set_color("#0F172A")
        else:
            lbl.set_color("#475569")
    for yi, (_, r) in zip(y_pos, df_s.iterrows()):
        ax.text(r["n_samples"] + 2.0, yi, f"{int(r['n_samples'])}", va="center", ha="left", fontsize=6.9, color="#475569")
    ax.set_xlim(0, df_s["n_samples"].max() * 1.15)
    ax.set_xlabel(f"Samples (N = {n_strict_tot}; {n_st_tot} studies, {n_mixed} mixed, {n_single_cls} single-class)")
    ax.set_title("A. Cohort composition and class imbalance", loc="left")
    ax.legend(loc="lower right", frameon=True)

    # Panel B: Starter x Curd technology heatmap
    ax = axes[1]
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

    im = ax.imshow(np.nan_to_num(mat, nan=0.5), cmap=HEAT_CMAP, vmin=0.0, vmax=1.0, aspect="auto")
    ax.set_xticks(np.arange(len(st_ord)))
    ax.set_xticklabels([s.replace("__MISSING__", "Unreported") for s in st_ord], fontsize=8.0)
    ax.set_yticks(np.arange(len(tech_ord)))
    ax.set_yticklabels([
        t.replace("__MISSING__", "Unreported").replace("Semicooked", "Semi-cooked").replace("_", " ")
        for t in tech_ord
    ], fontsize=8.0)
    for e in np.arange(-0.5, len(tech_ord) + 0.5, 1.0):
        ax.axhline(e, color="white", lw=1.6)
    for e in np.arange(-0.5, len(st_ord) + 0.5, 1.0):
        ax.axvline(e, color="white", lw=1.6)
    for sp in ax.spines.values():
        sp.set_visible(False)
    for i in range(len(tech_ord)):
        for j in range(len(st_ord)):
            n_val = int(ct_n.iloc[i, j])
            pct = mat[i, j] * 100.0
            col = "white" if (pct >= 78 or pct <= 18) else "#0F172A"
            ax.text(j, i, f"{pct:.0f}%\n(n={n_val})", ha="center", va="center", fontsize=7.8, color=col, fontweight="bold")
    ax.set_xlabel("Declared starter culture")
    ax.set_title("B. Raw-milk share by starter and curd technology", loc="left")
    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cbar.set_label("Raw-milk proportion", fontsize=8.0)

    # Panel C: Non-sequencing benchmarks & CLR across 5 key v5 tiers
    ax = axes[2]
    style_axes(ax, "y")
    tiers_show = [
        ("Tier1A_All6Mixed_Pooled5Fold", "within_study_auroc", "10 mixed\n(5-fold CV,\nws)"),
        ("Tier2B_LeaveLabGroupOut_WithinStudy6Mixed", "within_study_auroc", "18-lab\nLGO\n(ws)"),
        ("Tier2A_SelectedNonCooked_LeaveLabOut", "within_study_auroc", "Selected\nnon-cook.\n(LGO)"),
        ("Tier2A_CompleteMetadata_LeaveLabOut", "within_study_auroc", "Complete\nmeta.\n(LGO)"),
        ("Tier2B_LeaveLabGroupOut_Pooled", "auroc", "18-lab\nLGO\n(pooled)"),
    ]
    x = np.array([0.0, 1.0, 2.0, 3.0, 4.28])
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
        bars = ax.bar(x + (mi - 1) * w, vals, width=w, color=mcol, label=mlbl, edgecolor="white", linewidth=0.5)
        for b, v in zip(bars, vals):
            if np.isfinite(v):
                ax.text(b.get_x() + b.get_width() / 2, v + 0.013, f"{v:.2f}", ha="center", va="bottom", fontsize=6.8, fontweight="semibold", color="#1E293B")

    ax.axhline(0.50, ls="--", lw=1.0, color="#64748B")
    ax.axvline(3.64, ls=":", lw=1.2, color="#94A3B8")
    ax.set_ylim(0.25, 0.96)
    ax.set_xticks(x)
    ax.set_xticklabels([t[2] for t in tiers_show], fontsize=6.7)
    ax.set_ylabel("AUROC")
    ax.set_title("C. Benchmarks vs. microbiome\n(within-study & pooled)", loc="left", pad=52)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.015), frameon=True, fontsize=7.2, ncol=1)

    save_fig(fig, fig_dir, "F1_cohort_and_confounds")


def make_f2_within_study_and_re_forest(results_dir: Path, fig_dir: Path):
    deltas = pd.read_csv(results_dir / "phase1_v3_deltas.csv")
    perms = pd.read_csv(results_dir / "phase1_perm_null_200_v4.csv")
    side_perms = pd.read_csv(results_dir / "a_cond_perm_null_1000_v5.csv")
    res_json = json.loads((results_dir / "phase1_v3_results.json").read_text(encoding="utf-8"))
    side_sum = json.loads((results_dir / "side_a_v5_summary.json").read_text(encoding="utf-8"))

    fig, axes = plt.subplots(
        1, 2, figsize=(16.4, 6.4),
        gridspec_kw={"width_ratios": [1.46, 1.0], "wspace": 0.28}
    )

    # Panel A: Forest plot with 6 confirmatory contrasts, 7 mixed labs, and HKSJ RE summaries
    ax = axes[0]
    style_axes(ax, "x")
    order_tiers = [
        ("Tier1A_Mixed_UNINA_SM_2025", "Within-study CV: UNINA_SM_2025", "conf"),
        ("Tier1A_Mixed_DeFilippisF_xxxx", "Within-study CV: DeFilippisF_xxxx", "conf"),
        ("Tier1A_Mixed_WolfeBE_2014", "Within-study CV: WolfeBE_2014", "conf"),
        ("Tier1B_UNINA_to_NonUNINA_WithinStudy", "UNINA \u2192 other labs (within-study)", "conf"),
        ("Tier1B_NonUNINA_to_UNINA_WithinStudy", "Other labs \u2192 UNINA (within-study)", "conf"),
        ("Tier2B_LeaveLabGroupOut_WithinStudy6Mixed", "18-lab LGO within-study (10 mixed)", "conf"),
        ("Tier2B_LeaveLabGroupOut_Pooled", "18-lab LGO pooled (inflated)", "ref"),
        ("Tier2B_LeaveLabOut_Lab_WolfeBE_2014", "  Held-out lab: WolfeBE_2014", "lab"),
        ("Tier2B_LeaveLabOut_Lab_SantAnnaMF_2025", "  Held-out lab: SantAnnaMF_2025*", "lab"),
        ("Tier2B_LeaveLabOut_Lab_GardonH_2025", "  Held-out lab: GardonH_2025*", "lab"),
        ("Tier2B_LeaveLabOut_Lab_FalardeauJ_2023", "  Held-out lab: FalardeauJ_2023", "lab"),
        ("Tier2B_LeaveLabOut_Lab_UNINA", "  Held-out lab: UNINA", "lab"),
        ("Tier2B_LeaveLabOut_Lab_SaakC_2023", "  Held-out lab: SaakC_2023*", "lab"),
        ("Tier2B_LeaveLabOut_Lab_WalshAM_2020", "  Held-out lab: WalshAM_2020", "lab"),
    ]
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
    ax.axvline(0.0, ls="--", lw=1.1, color="#475569")
    for div_y in [y[5] - 0.5, y[6] - 0.5, y[13] - 0.5]:
        ax.axhline(div_y, color="#CBD5E1", lw=0.8, ls="-")

    for yi, (lbl, est, lo, hi, grp, pval) in zip(y, rows_plot):
        col = PAL["comb"] if grp == "conf" else (PAL["warn"] if grp == "re" else (PAL["meta"] if grp == "ref" else PAL["clr"]))
        marker = "D" if grp == "re" else ("s" if grp == "conf" else "o")
        ax.errorbar(
            est, yi, xerr=[[max(0, est - lo)], [max(0, hi - est)]],
            fmt=marker, color=col, capsize=3, ms=5.5, lw=1.6
        )
        if grp == "conf" and pd.notna(pval):
            ann = f"{est:+.3f} (Holm p={pval:.3f})"
        elif grp == "re":
            ann = f"{est:+.3f} (HKSJ p={pval:.3f})"
        else:
            ann = f"{est:+.3f}"
        ax.text(0.535, yi, ann, va="center", ha="left", fontsize=7.4, color=col, fontweight="semibold" if grp in ("conf", "re") else "normal")

    ax.set_yticks(y)
    ax.set_yticklabels([r[0] for r in rows_plot], fontsize=7.8)
    ax.set_xlabel("\u0394AUROC: learned stacking \u2212 recipe-only model (95% CI)")
    ax.set_xlim(-0.48, 0.99)
    ax.set_title("A. Confirmatory contrasts, 7 mixed labs, and HKSJ pooling", loc="left")
    ax.set_ylim(-1.10, len(rows_plot) - 0.35)
    ax.text(-0.46, -0.78, "*Starter culture unreported (recipe AUROC 0.50 when both tech & starter missing)", fontsize=6.7, color="#475569")

    # Panel B: Unconditional (200) vs. Recipe-Matched Conditional (1,000) Permutation Nulls
    ax = axes[1]
    style_axes(ax, "y")
    ps = res_json["permutation_summary"]
    cond_ws = side_sum["cond_perm"]["within_study"]
    bins = np.linspace(0.35, 0.90, 32)
    ax.hist(perms["Bio_CLR_LogReg_within_study_auroc"], bins=bins, density=True, alpha=0.60, color=PAL["clr"],
            edgecolor="white", linewidth=0.4,
            label=f"Unconditional within-study null (200 perms; mean {ps['Bio_CLR_within_study_null_mean']:.3f})")
    ax.hist(side_perms["within_study"], bins=bins, density=True, alpha=0.62, color=PAL["dl_erm"],
            edgecolor="white", linewidth=0.4,
            label=f"Recipe-matched within-study null (1,000 perms; mean {cond_ws['null_mean']:.3f})")
    ax.hist(perms["Bio_CLR_LogReg_pooled_auroc"], bins=bins, density=True, alpha=0.58, color=PAL["warn"],
            edgecolor="white", linewidth=0.4,
            label=f"Unconditional pooled null (200 perms; mean {ps['Bio_CLR_pooled_null_mean']:.3f})")

    ws_obs = ps["Bio_CLR_within_study_auroc_obs_matched_fixedC"]
    ws_p = ps["Bio_CLR_within_study_auroc_p_perm_matched"]
    pl_obs = ps["Bio_CLR_pooled_auroc_obs_matched_fixedC"]
    pl_p = ps["Bio_CLR_pooled_auroc_p_perm_matched"]

    ax.axvline(ws_obs, color=PAL["past"], ls="-", lw=2.2,
               label=f"Observed within-study = {ws_obs:.3f} (uncond. p={ws_p:.3f}; recipe p={cond_ws['p']:.3f})")
    ax.axvline(pl_obs, color="#7B241C", ls="--", lw=2.2,
               label=f"Observed pooled = {pl_obs:.3f} (uncond. p={pl_p:.3f}; recipe p={side_sum['cond_perm']['pooled']['p']:.3f})")
    ax.axvline(0.50, color="#64748B", ls=":", lw=1.0)
    ax.set_ylim(0, 15.8)
    ax.annotate("", xy=(ps["Bio_CLR_pooled_null_mean"], 13.8), xytext=(ps["Bio_CLR_within_study_null_mean"], 13.8),
                arrowprops={"arrowstyle": "<->", "color": "#475569", "lw": 1.1})
    ax.text((ps["Bio_CLR_pooled_null_mean"] + ps["Bio_CLR_within_study_null_mean"]) / 2, 14.2,
            f"+{ps['Bio_CLR_pooled_null_mean'] - ps['Bio_CLR_within_study_null_mean']:.3f} pooled inflation",
            ha="center", va="bottom", fontsize=7.3, color="#334155", fontweight="semibold")
    ax.set_xlabel("LGO AUROC of CLR logistic regression (fixed C = 0.05)")
    ax.set_ylabel("Density")
    ax.set_title("B. Unconditional and recipe-matched permutation nulls", loc="left", pad=86)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.015), frameon=True, fontsize=6.9, ncol=1)

    save_fig(fig, fig_dir, "F2_within_study_and_re_forest")


def make_f3_model_parity_and_heterogeneity(results_dir: Path, fig_dir: Path):
    p1_sum = pd.read_csv(results_dir / "phase1_v3_summary.csv")

    fig, axes = plt.subplots(
        1, 3, figsize=(17.0, 5.4),
        gridspec_kw={"width_ratios": [1.22, 0.96, 1.18], "wspace": 0.30}
    )

    def get_p1(tier, model, col="within_study_auroc"):
        r = p1_sum[(p1_sum["tier"] == tier) & (p1_sum["model"] == model)]
        return float(r[col].iloc[0])

    # Panel A: Full v5 Model-Family Parity & Fusion under 18-lab LGO (within-study)
    ax = axes[0]
    style_axes(ax, "y")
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
    bars = ax.bar(xs_a, vals_a, width=0.72, color=cols_a, edgecolor="white", linewidth=0.5)
    for b, v in zip(bars, vals_a):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.011, f"{v:.3f}", ha="center", va="bottom", fontsize=6.6, rotation=90, fontweight="semibold", color="#1E293B")
    ax.axvline(1.675, ls=":", lw=1.0, color="#94A3B8")
    ax.axvline(8.025, ls=":", lw=1.0, color="#94A3B8")
    ax.axhline(0.50, ls="--", lw=1.0, color="#64748B")
    ax.set_ylim(0.40, 0.94)
    ax.set_xticks(xs_a)
    ax.set_xticklabels([it[0] for it in items_a], fontsize=7.1, rotation=32, ha="right")
    ax.set_ylabel("18-lab LGO within-study AUROC")
    ax.set_title("A. Linear parity, tree models, and fusion", loc="left")

    # Panel B: Starter masking and study centering controls
    ax = axes[1]
    style_axes(ax, "y")
    sens_items = [
        ("CLR\n(pooled)", get_p1("Tier2B_LeaveLabGroupOut_Pooled", "Bio_CLR_LogReg", "auroc"), PAL["clr"]),
        ("Starter-mask\nCLR (pool)", get_p1("Tier2B_LeaveLabGroupOut_Pooled", "Ctrl_StarterMasked_CLR", "auroc"), PAL["comb"]),
        ("Starter-mask\nPA (pool)", get_p1("Tier2B_LeaveLabGroupOut_Pooled", "Ctrl_StarterMasked_PA", "auroc"), PAL["pa"]),
        ("Study-cent.\nCLR (pool)", get_p1("Tier2B_LeaveLabGroupOut_Pooled", "Sens_Bio_CLR_TestCentered", "auroc"), PAL["meta"]),
        ("CLR\n(ws)", get_p1("Tier2B_LeaveLabGroupOut_Pooled", "Bio_CLR_LogReg", "within_study_auroc"), PAL["clr"]),
        ("Starter-mask\nCLR (ws)", get_p1("Tier2B_LeaveLabGroupOut_Pooled", "Ctrl_StarterMasked_CLR", "within_study_auroc"), PAL["comb"]),
        ("Starter-mask\nPA (ws)", get_p1("Tier2B_LeaveLabGroupOut_Pooled", "Ctrl_StarterMasked_PA", "within_study_auroc"), PAL["pa"]),
        ("Study-cent.\nCLR (ws)", get_p1("Tier2B_LeaveLabGroupOut_Pooled", "Sens_Bio_CLR_TestCentered", "within_study_auroc"), PAL["meta"]),
    ]
    xs_b = np.array([0, 1, 2, 3, 4.35, 5.35, 6.35, 7.35])
    bs_b = ax.bar(xs_b, [s[1] for s in sens_items], color=[s[2] for s in sens_items], width=0.68, edgecolor="white", linewidth=0.5)
    for bb in bs_b:
        ax.text(bb.get_x() + bb.get_width() / 2, bb.get_height() + 0.011, f"{bb.get_height():.3f}", ha="center", va="bottom", fontsize=6.7, rotation=90, fontweight="semibold")
    ax.axhline(0.50, ls="--", lw=1.0, color="#64748B")
    ax.axvline(3.675, ls=":", lw=1.1, color="#94A3B8")
    ax.set_ylim(0.40, 0.94)
    ax.set_xticks(xs_b)
    ax.set_xticklabels([s[0] for s in sens_items], fontsize=6.8, rotation=32, ha="right")
    ax.set_ylabel("LGO AUROC")
    ax.set_title("B. Starter-masking and study-centering controls", loc="left")

    # Panel C: Per-laboratory LGO heterogeneity across all 7 independent mixed labs
    ax = axes[2]
    style_axes(ax, "y")
    lab_order = [
        ("Tier2B_LeaveLabOut_Lab_WolfeBE_2014", "WolfeBE\n(21 keys)"),
        ("Tier2B_LeaveLabOut_Lab_SantAnnaMF_2025", "SantAnnaMF*\n(3 keys)"),
        ("Tier2B_LeaveLabOut_Lab_GardonH_2025", "GardonH*\n(126 keys)"),
        ("Tier2B_LeaveLabOut_Lab_UNINA", "UNINA\n(165 keys)"),
        ("Tier2B_LeaveLabOut_Lab_FalardeauJ_2023", "FalardeauJ\n(15 keys)"),
        ("Tier2B_LeaveLabOut_Lab_WalshAM_2020", "WalshAM\n(14 keys)"),
        ("Tier2B_LeaveLabOut_Lab_SaakC_2023", "SaakC*\n(3 keys)"),
    ]
    xc = np.arange(len(lab_order))
    bw = 0.25
    for mi, (mkey, mlbl, mcol) in enumerate([
        ("Gauge_Metadata", "Recipe-only", PAL["meta"]),
        ("Bio_CLR_LogReg", "CLR logistic regression", PAL["clr"]),
        ("Combined_Stack_CLR_Meta", "Learned stacking", PAL["comb"]),
    ]):
        vals = [get_p1(tk, mkey, "within_study_auroc") for tk, _ in lab_order]
        bars = ax.bar(xc + (mi - 1) * bw, vals, width=bw, color=mcol, label=mlbl, edgecolor="white", linewidth=0.5)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 0.012, f"{v:.2f}", ha="center", va="bottom", fontsize=6.2, rotation=90, fontweight="semibold", color="#1E293B")
    ax.axhline(0.50, ls="--", lw=1.0, color="#64748B")
    ax.set_ylim(0.35, 1.10)
    ax.set_xticks(xc)
    ax.set_xticklabels([l[1] for l in lab_order], fontsize=7.0, rotation=22, ha="right")
    ax.set_ylabel("Held-out lab within-study AUROC")
    ax.set_title("C. Heterogeneity across 7 unseen mixed labs", loc="left", pad=46)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.015), frameon=True, fontsize=7.1, ncol=2)

    save_fig(fig, fig_dir, "F3_model_parity_and_heterogeneity")


def make_f4_conformal_lab_shift(results_dir: Path, fig_dir: Path):
    c1 = pd.read_csv(results_dir / "phase1_conformal_v3.csv")
    fac = pd.read_csv(results_dir / "phase1_facoltative_v3.csv")

    fig, axes = plt.subplots(
        1, 3, figsize=(16.4, 5.2),
        gridspec_kw={"width_ratios": [1.30, 1.0, 1.02], "wspace": 0.28}
    )

    # Panel A: Exact Table 3 / Section 3.5 CLR splits at alpha = 0.10
    ax = axes[0]
    style_axes(ax, "y")
    sub = c1[(c1["alpha"] == 0.10) & (c1["model"] == "Bio_CLR_LogReg")].copy()
    splits_ord = [
        ("Exchangeable_InUNINA_5Seed", "Within\nUNINA"),
        ("LabShift_UNINA_to_NonUNINA_Mixed", "UNINA \u2192\nothers\n(mixed)"),
        ("LabShift_NonUNINA_to_UNINA_Mixed", "Others \u2192\nUNINA\n(mixed)"),
        ("TechShift_Uncooked", "Uncooked\nheld out"),
        ("TechShift_Semicooked", "Semi-\ncooked\nheld out"),
        ("TechShift_Cooked_curd", "Cooked\ncurd\nheld out"),
        ("TechShift_Pasta_filata", "Pasta\nfilata\nheld out"),
    ]
    sub = sub.set_index("split").reindex([s[0] for s in splits_ord]).dropna(how="all")
    x = np.arange(len(sub))
    w = 0.26
    ax.bar(x - w, sub["cov_overall"], width=w, color=PAL["overall"], label="Overall", edgecolor="white", linewidth=0.4)
    ax.bar(x, sub["cov_raw"], width=w, color=PAL["raw"], label="Raw milk", edgecolor="white", linewidth=0.4)
    ax.bar(x + w, sub["cov_past"], width=w, color=PAL["past"], label="Pasteurized milk", edgecolor="white", linewidth=0.4)
    ax.axhline(0.90, ls="--", lw=1.2, color="#0F172A", label="Target 0.90")
    ax.set_ylim(0.0, 1.08)
    ax.set_xticks(x)
    ax.set_xticklabels([dict(splits_ord)[k] for k in sub.index], fontsize=7.3)
    ax.set_ylabel("Empirical coverage (\u03b1 = 0.10, fixed CLR model)")
    ax.set_title("A. Coverage within UNINA and under shift", loc="left", pad=42)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.015), frameon=True, fontsize=7.2, ncol=2)

    # Panel B: Operating trade-off (bounded non-overlapping callouts)
    ax = axes[1]
    style_axes(ax, "both")
    sub2 = c1[c1["alpha"] == 0.10].copy()
    for mname, col, mk, mlbl in [
        ("Bio_CLR_LogReg", PAL["clr"], "o", "CLR logistic regression"),
        ("Combined_Stack_CLR_Meta", PAL["comb"], "s", "Learned stacking"),
    ]:
        sm = sub2[sub2["model"] == mname]
        ax.scatter(sm["abstain_rate"] * 100, sm["singleton_acc"] * 100, c=col, marker=mk, s=52, alpha=0.88, edgecolors="white", linewidths=0.5, label=mlbl)

    label_offsets = {
        ("Bio_CLR_LogReg", "Exchangeable_InUNINA_5Seed"): ("Within UNINA (CLR)", (24.0, 69.0), "left"),
        ("Bio_CLR_LogReg", "LabShift_UNINA_to_NonUNINA_Mixed"): ("UNINA\u2192others mixed (CLR)", (14.0, 52.5), "left"),
        ("Bio_CLR_LogReg", "TechShift_Pasta_filata"): ("Pasta filata (CLR)", (20.0, 91.5), "left"),
        ("Bio_CLR_LogReg", "TechShift_Cooked_curd"): ("Cooked curd (CLR)", (32.0, 99.5), "left"),
        ("Combined_Stack_CLR_Meta", "LabShift_UNINA_to_NonUNINA_All"): ("UNINA\u2192others all (stack)", (21.0, 81.5), "left"),
        ("Combined_Stack_CLR_Meta", "Exchangeable_InUNINA_5Seed"): ("Within UNINA (stack)", (30.0, 88.0), "left"),
    }
    for (mname, sname), (txt, xy_txt, ha) in label_offsets.items():
        row = sub2[(sub2["model"] == mname) & (sub2["split"] == sname)]
        if len(row):
            xv = float(row["abstain_rate"].iloc[0]) * 100
            yv = float(row["singleton_acc"].iloc[0]) * 100
            ax.annotate(txt, (xv, yv), xytext=xy_txt, fontsize=6.8, ha=ha, color="#1E293B",
                        arrowprops={"arrowstyle": "-", "lw": 0.7, "color": "#64748B"})

    ax.set_xlabel("No-call rate (%)")
    ax.set_ylabel("Accuracy of single-label calls (%)")
    ax.set_xlim(-3, 56)
    ax.set_ylim(50, 104)
    ax.set_title("B. Operating trade-off: no-call rate vs. accuracy", loc="left", pad=42)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.015), frameon=True, fontsize=7.3, ncol=1)

    # Panel C: 200 Facoltative PDO calls
    ax = axes[2]
    style_axes(ax, "y")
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
        "CERTIFY_PAST": ("Pasteurized-milk call", PAL["past"], "white"),
    }
    for col in cols_use:
        lbl, bcol, tcol = dec_meta[col]
        vals = ct[col].to_numpy()
        ax.bar(np.arange(len(ct)), vals, bottom=bottom, width=0.58, color=bcol, label=lbl, edgecolor="white", linewidth=0.6)
        for xi, v in enumerate(vals):
            if v >= 7.0:
                ax.text(xi, bottom[xi] + v / 2, f"{v:.0f}%", ha="center", va="center", fontsize=8.0, fontweight="bold", color=tcol)
            elif v >= 2.0:
                ax.text(xi, bottom[xi] + v / 2, f"{v:.0f}%", ha="center", va="center", fontsize=6.6, fontweight="bold", color=tcol)
        bottom += vals
    ax.set_xticks(np.arange(len(ct)))
    ax.set_xticklabels(g_ord, fontsize=7.6)
    ax.set_ylim(0, 106)
    ax.set_ylabel("Share of samples (%)")
    ax.set_title("C. Optional-heat-treatment PDO calls (\u03b1 = 0.10)", loc="left", pad=42)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.015), frameon=True, fontsize=7.1, ncol=2)

    save_fig(fig, fig_dir, "F4_conformal_lab_shift")


def make_f5_dairy_guilds_and_biomarkers(results_dir: Path, fig_dir: Path):
    top_df = pd.read_csv(results_dir / "phase1_top_sgbs_v3.csv")
    guild_df = pd.read_csv(results_dir / "phase1_guild_summary_v3.csv")
    side_t = pd.read_csv(results_dir / "a_taxa_within_cell_v5.csv")
    res_json = json.loads((results_dir / "phase1_v3_results.json").read_text(encoding="utf-8"))
    n_lgo = int(res_json["n_lab_groups"])
    n_mix_st = int(res_json["n_mixed_studies"])

    fig, axes = plt.subplots(
        1, 3, figsize=(16.8, 5.8),
        gridspec_kw={"width_ratios": [0.95, 1.42, 1.15], "wspace": 0.62}
    )

    # Panel A: Summed SHAP by dairy guild
    ax = axes[0]
    style_axes(ax, "x")
    guild_plain = {
        "Other": "Other (ungrouped)",
        "Psychrotrophs_Enterobacterales": "Psychrotrophs &\nEnterobacterales",
        "NSLAB": "NSLAB",
        "Rind_Smear_Halotolerant": "Rind/smear\nhalotolerant",
        "Starters": "Starters",
        "Staphylococci": "Staphylococci",
    }
    gd = guild_df.sort_values("sum_exact_linear_shap", ascending=True).copy()
    y_g = np.arange(len(gd))
    ax.barh(y_g, gd["sum_exact_linear_shap"], color=PAL["clr"], height=0.65)
    for yi, (_, r) in enumerate(gd.iterrows()):
        kr = int(r["n_kit_risk_sgbs"])
        tag = f"n={int(r['n_sgbs'])} ({kr} kit-risk)" if kr > 0 else f"n={int(r['n_sgbs'])}"
        ax.text(r["sum_exact_linear_shap"] + 0.16, yi, tag, va="center", fontsize=7.3, color="#334155")
    ax.set_yticks(y_g)
    ax.set_yticklabels([guild_plain.get(g, g) for g in gd["guild"]], fontsize=7.9)
    ax.set_xlabel("Sum of exact linear SHAP values (log-odds)")
    ax.set_xlim(0, gd["sum_exact_linear_shap"].max() * 1.46)
    ax.set_title("A. Guild-level SHAP attributions", loc="left")

    # Panel B: Top 16 SHAP SGBs (18-fold LGO, n/10 mixed studies)
    ax = axes[1]
    style_axes(ax, "x")
    t16 = top_df.head(16).iloc[::-1].copy().reset_index(drop=True)
    y_t = np.arange(len(t16))
    cols_t = [
        PAL["defect"] if r["species"] == "Thermus_thermophilus"
        else (PAL["raw"] if r["lgo_coef_mean"] > 0 else PAL["past"])
        for _, r in t16.iterrows()
    ]
    ax.barh(y_t, t16["lgo_coef_mean"], xerr=t16["lgo_coef_std"], color=cols_t, height=0.68, capsize=2.4, alpha=0.92,
            error_kw={"elinewidth": 1.0, "ecolor": "#334155"})
    ax.axvline(0.0, color="#1E293B", lw=1.0)
    sp_labels = []
    for yi, r in t16.iterrows():
        sp_tex = fmt_species_tex(r["species"])
        tag = " (defect cohort)" if r["species"] == "Thermus_thermophilus" else (" (starter)" if bool(r["is_starter_masked_ctrl"]) else "")
        sp_labels.append(f"{sp_tex}{tag}")
        c_mix = int(r["mixed_studies_raw_gt_past"]) if r["lgo_coef_mean"] > 0 else int(r["mixed_studies_past_gt_raw"])
        x_txt = r["lgo_coef_mean"] + (r["lgo_coef_std"] + 0.025 if r["lgo_coef_mean"] >= 0 else -(r["lgo_coef_std"] + 0.025))
        ha = "left" if r["lgo_coef_mean"] >= 0 else "right"
        ax.text(x_txt, yi, f"{c_mix}/{n_mix_st}", va="center", ha=ha, fontsize=6.9, color="#334155")
    ax.set_yticks(y_t)
    ax.set_yticklabels(sp_labels, fontsize=7.4)
    ax.set_xlabel(f"Mean CLR coefficient across {n_lgo} LGO folds (\u00b1SD)")
    ax.set_xlim(-0.62, 0.90)
    ax.set_title(f"B. Top 16 SHAP SGBs (n/{n_mix_st} sign-concordant studies)", loc="left", pad=28)
    legend_handles = [
        Patch(facecolor=PAL["raw"], label="Raw enriched"),
        Patch(facecolor=PAL["past"], label="Past. enriched"),
        Patch(facecolor=PAL["defect"], label="Defect cohort"),
    ]
    ax.legend(handles=legend_handles, loc="lower center", bbox_to_anchor=(0.5, 1.015), frameon=True, fontsize=7.1, ncol=3)

    # Panel C: Same-recipe-cell prevalence shifts across 14 cells (2,901 pairs)
    ax = axes[2]
    style_axes(ax, "x")
    st_present = side_t[side_t["units_present"] > 0].sort_values("diff_pairweighted_all", ascending=True).copy().reset_index(drop=True)
    y_c = np.arange(len(st_present))
    cols_c = [PAL["raw"] if v > 0 else (PAL["past"] if v < 0 else "#64748B") for v in st_present["diff_pairweighted_all"]]
    ax.barh(y_c, st_present["diff_pairweighted_all"], color=cols_c, height=0.66, edgecolor="white", linewidth=0.4)
    ax.axvline(0.0, color="#1E293B", lw=1.0)
    for yi, r in st_present.iterrows():
        v = float(r["diff_pairweighted_all"])
        rg, pg = int(r["cells_raw_gt_past"]), int(r["cells_past_gt_raw"])
        x_t = (v + 0.020) if v >= 0 else 0.020
        ax.text(x_t, yi, f"{v:+.3f} ({rg}/{pg})", va="center", ha="left", fontsize=6.8, color="#334155")
    ax.set_yticks(y_c)
    ax.set_yticklabels([fmt_species_tex(s) for s in st_present["species"]], fontsize=7.4)
    ax.set_xlim(-0.18, 0.86)
    ax.set_xlabel("Pair-weighted prevalence diff. (raw \u2212 past.)")
    ax.set_title("C. Prevalence shifts within identical-recipe\ncells (14 cells, 2,901 pairs)", loc="left", fontsize=9.4)

    save_fig(fig, fig_dir, "F5_dairy_guilds_and_biomarkers")


def _md_table(df: pd.DataFrame) -> str:
    """Markdown table with 4-decimal rounding and an en dash for missing cells."""
    r = df.round(4)
    return r.astype(object).where(r.notna(), "\u2013").to_markdown(index=False)


def write_clean_tables(results_dir: Path, tab_dir: Path):
    # T1: Strict 22-study cohort summary
    audit = pd.read_csv(results_dir / "study_label_audit_20studies.csv")
    t1 = audit[[
        "dataset_name", "lab_group", "is_mixed_class", "n_samples", "n_products",
        "n_raw_samples", "n_past_samples", "n_raw_products", "n_past_products",
        "technologies", "starters", "accession_number"
    ]].copy()
    for col in ("technologies", "starters"):
        t1[col] = t1[col].astype(str).str.replace("__MISSING__", "Not reported", regex=False).str.replace("|", ", ", regex=False)
    t1.columns = [
        "Study", "Lab_Group", "Mixed_Class", "N_Samples", "N_Product_Keys",
        "Raw_Samples", "Past_Samples", "Raw_Keys", "Past_Keys",
        "Curd_Technologies", "Starters", "BioProject_Accession"
    ]
    t1.to_csv(tab_dir / "T1_strict_22study_cohort.csv", index=False)
    (tab_dir / "T1_strict_22study_cohort.md").write_text(t1.to_markdown(index=False), encoding="utf-8")

    # T2: Classical v5 contrasts (Stacking, Equal-weight, Mixed-only stacking, Concatenation)
    p1_del = pd.read_csv(results_dir / "phase1_v3_deltas.csv")
    t2 = p1_del[p1_del["combined_model"].isin([
        "Combined_Stack_CLR_Meta", "Combined_EqualLogit_CLR_Meta",
        "Combined_StackMixedOnly_CLR_Meta", "Combined_CLR_Concat_Meta"
    ])][[
        "tier", "combined_model", "delta_metric", "is_primary_confirmatory", "n", "n_products",
        "auroc_b", "auroc_a", "delta_auroc", "ci_low", "ci_high", "p_boot", "p_holm_primary"
    ]].copy()
    t2 = t2.rename(columns={"combined_model": "model_or_contrast", "p_holm_primary": "p_holm"})
    t2.to_csv(tab_dir / "T2_benchmark_primary_and_exploratory.csv", index=False)
    (tab_dir / "T2_benchmark_primary_and_exploratory.md").write_text(_md_table(t2), encoding="utf-8")

    # T3: All 36 v5 classical conformal configurations
    t3 = pd.read_csv(results_dir / "phase1_conformal_v3.csv")
    t3.to_csv(tab_dir / "T3_conformal_operating_characteristics.csv", index=False)
    (tab_dir / "T3_conformal_operating_characteristics.md").write_text(_md_table(t3), encoding="utf-8")

    # T4: Top 25 SHAP SGBs + L. rhamnosus (clean 10-mixed-study column names)
    top_df = pd.read_csv(results_dir / "phase1_top_sgbs_v3.csv")
    idx_keep = list(range(min(25, len(top_df))))
    lr_idx = top_df.index[top_df["species"] == "Lacticaseibacillus_rhamnosus"].tolist()
    for ii in lr_idx:
        if ii not in idx_keep:
            idx_keep.append(ii)
    t4 = top_df.loc[idx_keep, [
        "species", "guild", "is_starter_masked_ctrl", "is_kit_contaminant_risk",
        "lgo_coef_mean", "lgo_coef_std", "lgo_sign_consistency", "exact_linear_shap",
        "mixed_6study_mean_prod_prev_raw", "mixed_6study_mean_prod_prev_past",
        "mixed_studies_raw_gt_past", "mixed_studies_past_gt_raw"
    ]].copy()
    t4.loc[t4["species"] == "Thermus_thermophilus", "is_kit_contaminant_risk"] = False
    t4["cohort_note"] = np.where(t4["species"] == "Thermus_thermophilus", "Pink-defect cohort (Quigley et al., 2016)", "")
    t4["species"] = t4["species"].str.replace("_", " ", regex=False)
    t4["guild"] = t4["guild"].str.replace("_", " ", regex=False)
    t4 = t4.rename(columns={
        "mixed_6study_mean_prod_prev_raw": "mixed_10study_mean_prod_prev_raw",
        "mixed_6study_mean_prod_prev_past": "mixed_10study_mean_prod_prev_past",
    })
    t4.to_csv(tab_dir / "T4_top_sgbs_within_mixed_audit.csv", index=False)
    (tab_dir / "T4_top_sgbs_within_mixed_audit.md").write_text(_md_table(t4), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results-dir", type=str, default=r"H:\Amin_gouda\results_v5")
    ap.add_argument("--fig-dir", type=str, default=r"H:\Amin_gouda\PAPER_v7_REWRITE\figures")
    ap.add_argument("--tab-dir", type=str, default=r"H:\Amin_gouda\PAPER_v7_REWRITE\tables")
    args = ap.parse_args()

    res_dir = Path(args.results_dir)
    fig_dir = Path(args.fig_dir)
    tab_dir = Path(args.tab_dir)
    fig_dir.mkdir(parents=True, exist_ok=True)
    tab_dir.mkdir(parents=True, exist_ok=True)

    make_f1_cohort_and_confounds(res_dir, fig_dir)
    make_f2_within_study_and_re_forest(res_dir, fig_dir)
    make_f3_model_parity_and_heterogeneity(res_dir, fig_dir)
    make_f4_conformal_lab_shift(res_dir, fig_dir)
    make_f5_dairy_guilds_and_biomarkers(res_dir, fig_dir)
    write_clean_tables(res_dir, tab_dir)
    print(f"Generated 5 publication figures in {fig_dir} and 4 clean tables in {tab_dir}.")


if __name__ == "__main__":
    main()
