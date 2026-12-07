"""
Generate Publication Figures (F1-F5, 300-DPI PNG + vector PDF) and Tables (T1-T4, CSV + MD)
strictly from verified v2 outputs in results_v3/.

v5: same data and computation as generate_paper_figures_v3.py. Only the user-visible
labels differ (plain-language names). Outputs go to figures_v5/ and tables_v5/.
"""

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.titlesize": 10.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.5,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "legend.fontsize": 8.2,
    "figure.titlesize": 12.0,
    "figure.titleweight": "bold",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
})

PAL = {
    "meta": "#6C757D",
    "tech": "#ADB5BD",
    "clr": "#1F77B4",
    "comb": "#0B5345",
    "dl": "#D95F02",
    "warn": "#C0392B",
    "ok": "#1E8449",
    "raw": "#B03A2E",
    "past": "#2874A6",
}

# v5: plain-language names for labels (dict keys stay as the code names used to read the data)
MODEL_PLAIN = {
    "Bio_CLR_LogReg": "CLR logistic regression",
    "Combined_Stack_CLR_Meta": "Learned stacking",
}
DECISION_PLAIN = {
    "CERTIFY_RAW": "Raw-milk call",
    "ABSTAIN": "No call",
    "CERTIFY_PAST": "Pasteurized-milk call",
    "EMPTY_OOD": "Empty prediction set",
}
GUILD_PLAIN = {
    "Other": "Other (ungrouped)",
    "Psychrotrophs_Enterobacterales": "Psychrotrophs and Enterobacterales",
    "NSLAB": "Non-starter lactic acid bacteria",
    "Rind_Smear_Halotolerant": "Rind/smear halotolerant taxa",
    "Starters": "Starters",
    "Staphylococci": "Staphylococci",
}
STUDY_PLAIN = {"DeFilippisF_xxxx": "De Filippis dataset"}


def plain_study(name):
    return STUDY_PLAIN.get(name, name)


def save_fig(fig, out_dir: Path, stem: str):
    fig.savefig(out_dir / f"{stem}.png", dpi=300, bbox_inches="tight")
    fig.savefig(out_dir / f"{stem}.pdf", bbox_inches="tight")
    plt.close(fig)


def make_f1_cohort_and_confounds(results_dir: Path, fig_dir: Path):
    audit = pd.read_csv(results_dir / "study_label_audit_20studies.csv")
    res_json = json.loads((results_dir / "phase1_v3_results.json").read_text(encoding="utf-8"))
    oof_lgo = pd.read_csv(results_dir / "oof" / "oof_Tier2B_LGO.csv")
    p1_sum = pd.read_csv(results_dir / "phase1_v3_summary.csv")
    n_strict_tot = int(res_json["n_strict"])
    n_st_tot = int(res_json["n_studies"])
    n_single_cls = int((~audit["is_mixed_class"]).sum())

    fig, axes = plt.subplots(1, 3, figsize=(15.5, 5.2), gridspec_kw={"width_ratios": [1.25, 1.05, 1.0]})

    # Panel A: 21-study class composition (sorted)
    df_s = audit.sort_values("n_samples", ascending=True).copy()
    labels = [
        f"{plain_study(r['dataset_name'])} ({'mixed' if r['is_mixed_class'] else 'single-class'})"
        for _, r in df_s.iterrows()
    ]
    y_pos = np.arange(len(df_s))
    axes[0].barh(y_pos, df_s["n_raw_samples"], color=PAL["raw"], label="Raw milk")
    axes[0].barh(y_pos, df_s["n_past_samples"], left=df_s["n_raw_samples"], color=PAL["past"], label="Pasteurized milk")
    axes[0].set_yticks(y_pos)
    axes[0].set_yticklabels(labels, fontsize=7.6)
    axes[0].set_xlabel(f"Samples (N = {n_strict_tot} across {n_st_tot} studies; {n_single_cls} single-class)")
    axes[0].set_title("A. Study composition and class imbalance")
    axes[0].legend(loc="lower right", frameon=True)

    # Panel B: Starter x Technology raw proportion heatmap with counts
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

    im = axes[1].imshow(np.nan_to_num(mat, nan=-0.1), cmap="RdYlBu_r", vmin=0.0, vmax=1.0, aspect="auto")
    axes[1].set_xticks(np.arange(len(st_ord)))
    axes[1].set_xticklabels([s.replace("__MISSING__", "Not reported") for s in st_ord], rotation=15)
    axes[1].set_yticks(np.arange(len(tech_ord)))
    axes[1].set_yticklabels([t.replace("__MISSING__", "Not reported").replace("Semicooked", "Semi-cooked").replace("_", " ") for t in tech_ord])
    for i in range(len(tech_ord)):
        for j in range(len(st_ord)):
            n_val = int(ct_n.iloc[i, j])
            if n_val == 0:
                axes[1].text(j, i, "n=0", ha="center", va="center", fontsize=8, color="#555555")
            else:
                pct = mat[i, j] * 100.0
                col = "white" if (pct > 75 or pct < 20) else "black"
                axes[1].text(j, i, f"{pct:.0f}%\n(n={n_val})", ha="center", va="center", fontsize=7.8, color=col, fontweight="bold")
    axes[1].set_title("B. Raw-milk share by starter and curd technology")
    cbar = fig.colorbar(im, ax=axes[1], fraction=0.046, pad=0.04)
    cbar.set_label("Proportion of raw-milk samples", fontsize=8.2)

    # Panel C: Confound gauges across key validation tiers
    tiers_show = [
        ("Tier1A_All6Mixed_Pooled5Fold", "All 6 Mixed\n(5-Fold CV)"),
        ("Tier2B_LeaveLabGroupOut_Pooled", "Leave-Lab-Out\n(Pooled)"),
        ("Tier2B_LeaveLabGroupOut_WithinStudy6Mixed", "Leave-Lab-Out\n(Within-Study)"),
        ("Tier2A_SelectedNonCooked_5Fold", "Selected Non-Cooked\n(5-Fold CV)"),
    ]
    x = np.arange(len(tiers_show))
    w = 0.24
    for mi, (mkey, mlbl, mcol) in enumerate([
        ("Gauge_Technical", "Sequencing-protocol model (kit, platform, reads)", PAL["tech"]),
        ("Gauge_Metadata", "Recipe-only model", PAL["meta"]),
        ("Bio_CLR_LogReg", "CLR logistic regression", PAL["clr"]),
    ]):
        vals = []
        for tkey, _ in tiers_show:
            if tkey == "Tier2B_LeaveLabGroupOut_WithinStudy6Mixed":
                r = p1_sum[(p1_sum["tier"] == "Tier2B_LeaveLabGroupOut_WithinStudy6Mixed") & (p1_sum["model"] == mkey)]
                vals.append(float(r["within_study_auroc"].iloc[0]) if len(r) else np.nan)
            else:
                r = p1_sum[(p1_sum["tier"] == tkey) & (p1_sum["model"] == mkey)]
                vals.append(float(r["auroc"].iloc[0]) if len(r) else np.nan)
        bars = axes[2].bar(x + (mi - 1) * w, vals, width=w, color=mcol, label=mlbl)
        for b, v in zip(bars, vals):
            if np.isfinite(v):
                axes[2].text(b.get_x() + b.get_width() / 2, v + 0.012, f"{v:.2f}", ha="center", va="bottom", fontsize=7.0)

    axes[2].axhline(0.5, ls="--", lw=1.0, color="#888888")
    axes[2].set_ylim(0.25, 1.15)
    axes[2].set_xticks(x)
    axes[2].set_xticklabels([
        "Six mixed studies\n(pooled CV)", "LGO\n(pooled)", "LGO\n(within-study)", "Selected\nnon-cooked\n(CV)"
    ], fontsize=7.6)
    axes[2].set_ylabel("AUROC")
    axes[2].set_title("C. Recipe and sequencing-protocol confound models")
    axes[2].legend(loc="upper center", frameon=True, fontsize=7.2, ncol=1)

    fig.suptitle("Figure 1. Cohort structure, recipe and laboratory confounding, and within- versus cross-study performance\n(curatedFoodMetagenomicData [cFMD] v1.3.2; LGO = leave-one-laboratory-group-out)")
    fig.tight_layout()
    save_fig(fig, fig_dir, "F1_cohort_and_confounds")


def make_f2_within_study_and_re_forest(results_dir: Path, fig_dir: Path):
    deltas = pd.read_csv(results_dir / "phase1_v3_deltas.csv")
    _pf = results_dir / "phase1_perm_null_200_v4.csv"
    perms = pd.read_csv(_pf if _pf.exists() else results_dir / "phase1_perm_null_200_v3.csv")
    res_json = json.loads((results_dir / "phase1_v3_results.json").read_text(encoding="utf-8"))

    fig, axes = plt.subplots(1, 2, figsize=(14.5, 5.4), gridspec_kw={"width_ratios": [1.3, 1.0]})

    # Panel A: Forest plot of 6-test primary family + 6 individual mixed studies under LGO + RE summary
    order_tiers = [
        ("Tier1A_Mixed_UNINA_SM_2025", "Within-study CV: UNINA_SM_2025"),
        ("Tier1A_Mixed_DeFilippisF_xxxx", "Within-study CV: De Filippis dataset"),
        ("Tier1A_Mixed_WolfeBE_2014", "Within-study CV: WolfeBE_2014"),
        ("Tier1B_UNINA_to_NonUNINA_WithinStudy", "Naples group \u2192 other labs (within-study)"),
        ("Tier1B_NonUNINA_to_UNINA_WithinStudy", "Other labs \u2192 Naples group (within-study)"),
        ("Tier2B_LeaveLabGroupOut_WithinStudy6Mixed", "LGO, within-study (6 mixed studies)"),
        ("Tier2B_LeaveLabGroupOut_Pooled", "LGO, pooled (inflated reference)"),
        ("Tier2B_LeaveLabOut_in_UNINA_SM_2025", "  LGO in UNINA_SM_2025"),
        ("Tier2B_LeaveLabOut_in_DeFilippisF_xxxx", "  LGO in De Filippis dataset"),
        ("Tier2B_LeaveLabOut_in_MASTER_WP4_UNINA_1", "  LGO in MASTER_WP4_UNINA_1"),
        ("Tier2B_LeaveLabOut_in_CM_UNINA_FFOOD", "  LGO in CM_UNINA_FFOOD"),
        ("Tier2B_LeaveLabOut_in_WolfeBE_2014", "  LGO in WolfeBE_2014"),
        ("Tier2B_LeaveLabOut_in_WalshAM_2020", "  LGO in WalshAM_2020"),
    ]
    sub = deltas[deltas["combined_model"] == "Combined_Stack_CLR_Meta"].set_index("tier")
    re_lgo = res_json["re_meta_analysis"]["RE_LGO_6Mixed"]

    rows_plot = []
    for tkey, tlbl in order_tiers:
        if tkey in sub.index:
            r = sub.loc[tkey]
            rows_plot.append((
                tlbl, float(r["delta_auroc"]), float(r["ci_low"]), float(r["ci_high"]),
                bool(r["is_primary_confirmatory"]), r.get("p_holm_primary", np.nan)
            ))
    rows_plot.append((
        f"Random-effects meta-analysis\n(6 mixed studies, LGO, I\u00b2={re_lgo['I2_pct']:.0f}%)",
        float(re_lgo["re_est"]), float(re_lgo["ci_wald_low"]), float(re_lgo["ci_wald_high"]),
        False, float(re_lgo["p_wald"])
    ))

    y = np.arange(len(rows_plot))[::-1]
    axes[0].axvline(0.0, ls="--", lw=1.1, color="#555555")
    for yi, (lbl, est, lo, hi, is_prim, pval) in zip(y, rows_plot):
        col = PAL["comb"] if is_prim else (PAL["warn"] if "Random-effects" in lbl else ("#7F8C8D" if "pooled" in lbl else PAL["clr"]))
        marker = "D" if "Random-effects" in lbl else ("s" if is_prim else "o")
        axes[0].errorbar(est, yi, xerr=[[max(0, est - lo)], [max(0, hi - est)]], fmt=marker, color=col, capsize=3, ms=5.5, lw=1.6)
        p_txt = f" Holm p={pval:.3f}" if (is_prim and pd.notna(pval)) else (f" p={pval:.3f}" if "Random-effects" in lbl else "")
        axes[0].text(max(hi, 0.02) + 0.012, yi, f"{est:+.3f}{p_txt}", va="center", fontsize=7.5, color=col)

    axes[0].set_yticks(y)
    axes[0].set_yticklabels([r[0] for r in rows_plot], fontsize=8.0)
    axes[0].set_xlabel("Change in AUROC: learned stacking \u2212 recipe-only model (95% CI)")
    axes[0].set_xlim(-1.05, 0.72)
    axes[0].set_title("A. Six confirmatory tests, per-study LGO and random-effects meta-analysis")

    # Panel B: 200-Permutation Null (Pooled vs Within-Study AUROC)
    ps = res_json["permutation_summary"]
    bins = np.linspace(0.35, 0.90, 32)
    axes[1].hist(perms["Bio_CLR_LogReg_within_study_auroc"], bins=bins, alpha=0.72, color=PAL["clr"], label=f"Within-study null (mean={ps['Bio_CLR_within_study_null_mean']:.3f})")
    axes[1].hist(perms["Bio_CLR_LogReg_pooled_auroc"], bins=bins, alpha=0.72, color=PAL["warn"], label=f"Pooled null (mean={ps['Bio_CLR_pooled_null_mean']:.3f}, single-class inflation)")
    _m = "Bio_CLR_within_study_auroc_obs_matched_fixedC" in ps
    ws_obs = ps["Bio_CLR_within_study_auroc_obs_matched_fixedC"] if _m else ps["Bio_CLR_within_study_obs"]
    ws_p = ps["Bio_CLR_within_study_auroc_p_perm_matched"] if _m else ps["Bio_CLR_within_study_p_perm"]
    pl_obs = ps["Bio_CLR_pooled_auroc_obs_matched_fixedC"] if _m else ps["Bio_CLR_pooled_obs"]
    pl_p = ps["Bio_CLR_pooled_auroc_p_perm_matched"] if _m else ps["Bio_CLR_pooled_p_perm"]
    _tag = " (same pipeline as null)" if _m else ""
    axes[1].axvline(ws_obs, color=PAL["clr"], ls="-", lw=2.2, label=f"Observed within-study = {ws_obs:.3f} (p={ws_p:.3f}){_tag}")
    axes[1].axvline(pl_obs, color=PAL["warn"], ls="--", lw=2.2, label=f"Observed pooled = {pl_obs:.3f} (p={pl_p:.3f}){_tag}")
    axes[1].axvline(0.50, color="#444444", ls=":", lw=1.0)
    axes[1].set_xlabel("LGO AUROC of CLR logistic regression")
    axes[1].set_ylabel("Count (200 within-study permutations)")
    axes[1].set_title("B. 200-permutation null: true ~0.50 vs. inflated pooled")
    axes[1].legend(loc="upper left", frameon=True, fontsize=7.4)

    fig.suptitle("Figure 2. Confirmatory within-study contrasts, and why pooled cross-study AUROC is inflated\n(LGO = leave-one-laboratory-group-out)")
    fig.tight_layout()
    save_fig(fig, fig_dir, "F2_within_study_and_re_forest")


def make_f3_ablations_and_dl_concede(results_dir: Path, fig_dir: Path):
    p1_sum = pd.read_csv(results_dir / "phase1_v3_summary.csv")
    p2_sum = pd.read_csv(results_dir / "phase2_v3_summary.csv")
    p2_del = pd.read_csv(results_dir / "phase2_v3_deltas.csv")
    p2_json = json.loads((results_dir / "phase2_v3_results.json").read_text(encoding="utf-8"))

    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.9))

    # Panel A: Classical vs Set-Transformer Win-or-Concede (LGO within-study & pooled)
    bars_a = [
        ("Within-study\nmicrobiome only",
         float(p1_sum.loc[(p1_sum["tier"] == "Tier2B_LeaveLabGroupOut_WithinStudy6Mixed") & (p1_sum["model"] == "Bio_CLR_LogReg"), "within_study_auroc"].iloc[0]),
         float(p2_sum.loc[(p2_sum["tier"] == "Tier2B_LeaveLabGroupOut_WithinStudy6Mixed") & (p2_sum["model"] == "SetTrans_DairyPre_GroupDRO"), "within_study_auroc_ens"].iloc[0])),
        ("Within-study\nplus recipe model",
         float(p1_sum.loc[(p1_sum["tier"] == "Tier2B_LeaveLabGroupOut_WithinStudy6Mixed") & (p1_sum["model"] == "Combined_Stack_CLR_Meta"), "within_study_auroc"].iloc[0]),
         float(p2_sum.loc[(p2_sum["tier"] == "Tier2B_LeaveLabGroupOut_WithinStudy6Mixed") & (p2_sum["model"] == "Combined_SetTrans_DairyPre_GroupDRO_Meta"), "within_study_auroc_ens"].iloc[0])),
        ("Pooled LGO\nmicrobiome only",
         float(p1_sum.loc[(p1_sum["tier"] == "Tier2B_LeaveLabGroupOut_Pooled") & (p1_sum["model"] == "Bio_CLR_LogReg"), "auroc"].iloc[0]),
         float(p2_sum.loc[(p2_sum["tier"] == "Tier2B_LeaveLabGroupOut_Pooled") & (p2_sum["model"] == "SetTrans_DairyPre_GroupDRO"), "auroc_ens"].iloc[0])),
        ("Pooled LGO\nplus recipe model",
         float(p1_sum.loc[(p1_sum["tier"] == "Tier2B_LeaveLabGroupOut_Pooled") & (p1_sum["model"] == "Combined_Stack_CLR_Meta"), "auroc"].iloc[0]),
         float(p2_sum.loc[(p2_sum["tier"] == "Tier2B_LeaveLabGroupOut_Pooled") & (p2_sum["model"] == "Combined_SetTrans_DairyPre_GroupDRO_Meta"), "auroc_ens"].iloc[0])),
    ]
    x = np.arange(len(bars_a))
    w = 0.34
    v1 = [b[1] for b in bars_a]
    v2 = [b[2] for b in bars_a]
    b1 = axes[0].bar(x - w/2, v1, width=w, color=PAL["clr"], label="CLR logistic regression / learned stacking")
    b2 = axes[0].bar(x + w/2, v2, width=w, color=PAL["dl"], label="Set Transformer (dairy-pretrained, group-robust)")
    for bb in list(b1) + list(b2):
        axes[0].text(bb.get_x() + bb.get_width()/2, bb.get_height() + 0.014, f"{bb.get_height():.3f}", ha="center", va="bottom", fontsize=7.3)
    axes[0].set_ylim(0.30, 1.10)
    axes[0].set_xticks(x)
    axes[0].set_xticklabels([b[0] for b in bars_a], fontsize=8.0)
    axes[0].set_ylabel("AUROC")
    axes[0].set_title("A. Superiority rule: CLR regression vs. Set Transformer")
    axes[0].legend(loc="upper left", frameon=True, fontsize=7.4)

    # Panel B: Starter-masking & Test-Centering Sensitivity + Study-ID probe
    def get_lgo(model, col="auroc"):
        r = p1_sum[(p1_sum["tier"] == "Tier2B_LeaveLabGroupOut_Pooled") & (p1_sum["model"] == model)]
        return float(r[col].iloc[0]) if len(r) else np.nan

    sens_items = [
        ("CLR\n(pooled)", get_lgo("Bio_CLR_LogReg", "auroc")),
        ("Starter-masked\n(pooled)", get_lgo("Ctrl_StarterMasked_CLR", "auroc")),
        ("Study-centered\n(pooled)", get_lgo("Sens_Bio_CLR_TestCentered", "auroc")),
        ("CLR\n(within-study)", get_lgo("Bio_CLR_LogReg", "within_study_auroc")),
        ("Starter-masked\n(within-study)", get_lgo("Ctrl_StarterMasked_CLR", "within_study_auroc")),
        ("Study-centered\n(within-study)", get_lgo("Sens_Bio_CLR_TestCentered", "within_study_auroc")),
    ]
    xs = np.arange(len(sens_items))
    cols_s = [PAL["clr"], PAL["comb"], PAL["meta"], PAL["clr"], PAL["comb"], PAL["meta"]]
    bs = axes[1].bar(xs, [s[1] for s in sens_items], color=cols_s, width=0.62)
    for bb in bs:
        axes[1].text(bb.get_x() + bb.get_width()/2, bb.get_height() + 0.012, f"{bb.get_height():.3f}", ha="center", va="bottom", fontsize=7.3)
    axes[1].set_ylim(0.5, 0.96)
    axes[1].set_xticks(xs)
    axes[1].set_xticklabels([s[0] for s in sens_items], fontsize=7.2, rotation=20, ha="right")
    axes[1].set_ylabel("LGO AUROC")
    axes[1].set_title("B. Starter-masking and study-centering controls")

    # Panel C: SetTrans Ablations (Scratch vs DairyPre ERM vs GroupDRO) + Study-ID probe
    ab_tiers = [
        ("Tier2B_LeaveLabGroupOut_WithinStudy6Mixed", "LGO\nwithin-study", "within_study_auroc_ens"),
        ("Tier2B_LeaveLabGroupOut_Pooled", "LGO\npooled", "auroc_ens"),
        ("Tier1A_Mixed_DeFilippisF_xxxx", "De Filippis dataset\n(5-fold CV)", "auroc_ens"),
    ]
    xa = np.arange(len(ab_tiers))
    for mi, (mk, ml, mc) in enumerate([
        ("SetTrans_Scratch", "No pretraining", "#95A5A6"),
        ("SetTrans_DairyPre_ERM", "Dairy-pretrained, standard", "#F39C12"),
        ("SetTrans_DairyPre_GroupDRO", "Dairy-pretrained, group-robust", PAL["dl"]),
    ]):
        vals = []
        for tk, _, colname in ab_tiers:
            r = p2_sum[(p2_sum["tier"] == tk) & (p2_sum["model"] == mk)]
            vals.append(float(r[colname].iloc[0]) if len(r) else np.nan)
        bb = axes[2].bar(xa + (mi - 1) * 0.25, vals, width=0.25, color=mc, label=ml)
        for b, v in zip(bb, vals):
            if np.isfinite(v):
                axes[2].text(b.get_x() + b.get_width()/2, v + 0.012, f"{v:.2f}", ha="center", va="bottom", fontsize=7.2)
    axes[2].set_ylim(0.45, 1.08)
    axes[2].set_xticks(xa)
    axes[2].set_xticklabels([a[1] for a in ab_tiers], fontsize=8.0)
    axes[2].set_ylabel("AUROC")
    axes[2].set_title(
        f"C. Set Transformer ablations (study-identity probe accuracy/F1:\nstandard={p2_json['study_id_probe_acc_erm_mean']:.2f}/{p2_json.get('study_id_probe_macro_f1_erm_mean', np.nan):.2f}, "
        f"group-robust={p2_json['study_id_probe_acc_groupdro_mean']:.2f}/{p2_json.get('study_id_probe_macro_f1_groupdro_mean', np.nan):.2f})",
        fontsize=8.6,
    )
    axes[2].legend(loc="upper left", frameon=True, fontsize=7.3)

    fig.suptitle("Figure 3. Deep-network superiority test, starter controls and study-invariance diagnostics\n(LGO = leave-one-laboratory-group-out)")
    fig.tight_layout()
    save_fig(fig, fig_dir, "F3_ablations_and_dl_concede")


def make_f4_conformal_lab_shift(results_dir: Path, fig_dir: Path):
    c1 = pd.read_csv(results_dir / "phase1_conformal_v3.csv")
    fac = pd.read_csv(results_dir / "phase1_facoltative_v3.csv")

    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.9), gridspec_kw={"width_ratios": [1.15, 1.0, 1.05]})

    # Panel A: Coverage vs Nominal 90% under Exchangeable vs Lab Shift vs Tech Shift
    sub = c1[(c1["alpha"] == 0.10) & (c1["model"] == "Bio_CLR_LogReg")].copy()
    splits_ord = [
        ("Exchangeable_InUNINA_5Seed", "Exchangeable\n(within\nNaples)"),
        ("LabShift_UNINA_to_NonUNINA_All", "Lab shift\n(Naples \u2192\nothers)"),
        ("LabShift_NonUNINA_to_UNINA_All", "Lab shift\n(others \u2192\nNaples)"),
        ("TechShift_Uncooked", "Curd shift\n(uncooked)"),
        ("TechShift_Cooked_curd", "Curd shift\n(cooked\ncurd)"),
        ("TechShift_Pasta_filata", "Curd shift\n(pasta\nfilata)"),
    ]
    sub = sub.set_index("split").reindex([s[0] for s in splits_ord]).dropna(how="all")
    x = np.arange(len(sub))
    w = 0.26
    axes[0].bar(x - w, sub["cov_overall"], width=w, color="#34495E", label="Overall coverage")
    axes[0].bar(x, sub["cov_raw"], width=w, color=PAL["raw"], label="Raw-milk coverage")
    axes[0].bar(x + w, sub["cov_past"], width=w, color=PAL["past"], label="Pasteurized coverage")
    axes[0].axhline(0.90, ls="--", lw=1.3, color="black", label="Nominal 1 \u2212 \u03b1 = 0.90")
    axes[0].set_ylim(0.0, 1.08)
    axes[0].set_xticks(x)
    axes[0].set_xticklabels([dict(splits_ord)[k] for k in sub.index], fontsize=7.5)
    axes[0].set_ylabel("Empirical coverage (fixed model)")
    axes[0].set_title("A. Coverage under lab and curd shift (CLR model)")
    axes[0].legend(loc="lower right", frameon=True, fontsize=7.2)

    # Panel B: Set-Size / Abstention vs Singleton Accuracy
    sub2 = c1[c1["alpha"] == 0.10].copy()
    for mname, col, mk in [("Bio_CLR_LogReg", PAL["clr"], "o"), ("Combined_Stack_CLR_Meta", PAL["comb"], "s")]:
        sm = sub2[sub2["model"] == mname]
        axes[1].scatter(sm["abstain_rate"] * 100, sm["singleton_acc"] * 100, c=col, marker=mk, s=55, alpha=0.85, label=MODEL_PLAIN[mname])
        label_offsets = {
            ("Bio_CLR_LogReg", "Exchangeable_InUNINA_5Seed"): ("Within Naples (CLR)", (3, -6)),
            ("Bio_CLR_LogReg", "LabShift_UNINA_to_NonUNINA_All"): ("Naples\u2192others (CLR)", (3, -3)),
            ("Bio_CLR_LogReg", "TechShift_Pasta_filata"): ("Pasta filata (CLR)", (4, 2)),
            ("Combined_Stack_CLR_Meta", "LabShift_UNINA_to_NonUNINA_All"): ("Naples\u2192others (stacking)", (3, 3)),
            ("Combined_Stack_CLR_Meta", "LabShift_NonUNINA_to_UNINA_All"): ("Others\u2192Naples (stacking)", (4, -5)),
        }
        for _, r in sm.iterrows():
            key = (mname, r["split"])
            if key in label_offsets:
                txt, (dx, dy) = label_offsets[key]
                xv, yv = r["abstain_rate"] * 100, r["singleton_acc"] * 100
                axes[1].annotate(txt, (xv, yv), xytext=(xv + dx, yv + dy), fontsize=6.9,
                                 arrowprops={"arrowstyle": "-", "lw": 0.6, "color": "#555555"})
    axes[1].set_xlabel("No-call rate (%)")
    axes[1].set_ylabel("Accuracy of single-label calls (%)")
    axes[1].set_xlim(-4, 58)
    axes[1].set_ylim(45, 104)
    axes[1].set_title("B. Operating trade-off: no-call rate vs. call accuracy")
    axes[1].legend(loc="lower left", frameon=True, fontsize=7.4)

    # Panel C: 200 Facoltative PDO Audit (LeaveLabOut vs Unseen DecadtH_2024)
    fac["group_lbl"] = np.where(
        fac["provenance"] == "Unseen_Study_PDO",
        "Unseen external\nPDO study (n=19)",
        np.where(fac["milk_processing"] == "Raw", "Leave-lab-out PDO\nraw-declared", "Leave-lab-out PDO\npasteurized-declared")
    )
    ct = pd.crosstab(fac["group_lbl"], fac["conformal_decision_90_CLR"], normalize="index") * 100.0
    for col in ["CERTIFY_RAW", "ABSTAIN", "CERTIFY_PAST", "EMPTY_OOD"]:
        if col not in ct.columns:
            ct[col] = 0.0
    ct = ct[["CERTIFY_RAW", "ABSTAIN", "CERTIFY_PAST", "EMPTY_OOD"]]
    g_ord = [g for g in ["Leave-lab-out PDO\nraw-declared", "Leave-lab-out PDO\npasteurized-declared", "Unseen external\nPDO study (n=19)"] if g in ct.index]
    ct = ct.loc[g_ord]
    bottom = np.zeros(len(ct))
    dec_cols = {"CERTIFY_RAW": PAL["raw"], "ABSTAIN": "#F4D03F", "CERTIFY_PAST": PAL["past"], "EMPTY_OOD": "#7F8C8D"}
    for col in ct.columns:
        vals = ct[col].to_numpy()
        axes[2].bar(np.arange(len(ct)), vals, bottom=bottom, color=dec_cols[col], label=DECISION_PLAIN[col])
        for xi, v in enumerate(vals):
            if v >= 7.0:
                axes[2].text(xi, bottom[xi] + v / 2, f"{v:.0f}%", ha="center", va="center", fontsize=7.6, fontweight="bold")
        bottom += vals
    axes[2].set_xticks(np.arange(len(ct)))
    axes[2].set_xticklabels(g_ord, fontsize=7.7)
    axes[2].set_ylim(0, 122)
    axes[2].set_ylabel("Share of samples (%)")
    axes[2].set_title("C. PDO cheeses with optional heat treatment:\nconformal calls (\u03b1 = 0.10)")
    axes[2].legend(loc="upper center", frameon=True, fontsize=6.8, ncol=2)

    fig.suptitle("Figure 4. Class-conditional (Mondrian) conformal coverage under shift, and calls on PDO cheeses with optional heat treatment")
    fig.tight_layout()
    save_fig(fig, fig_dir, "F4_conformal_lab_shift")


def make_f5_dairy_guilds_and_biomarkers(results_dir: Path, fig_dir: Path):
    top_df = pd.read_csv(results_dir / "phase1_top_sgbs_v3.csv")
    guild_df = pd.read_csv(results_dir / "phase1_guild_summary_v3.csv")
    eco_df = pd.read_csv(results_dir / "phase1_ecological_cooccurrence_v3.csv")

    fig, axes = plt.subplots(1, 3, figsize=(15.5, 5.2), gridspec_kw={"width_ratios": [1.0, 1.35, 0.95]})

    # Panel A: Guild attribution summary
    gd = guild_df.sort_values("sum_exact_linear_shap", ascending=True).copy()
    # Salter et al. (2014) do not list Thermus; count flagged SGBs without it (matches the manuscript text)
    _th = top_df[top_df["is_kit_contaminant_risk"].astype(bool) & top_df["species"].astype(str).str.contains("Thermus")]
    for _g, _n in _th.groupby("guild").size().items():
        gd.loc[gd["guild"] == _g, "n_kit_risk_sgbs"] = gd.loc[gd["guild"] == _g, "n_kit_risk_sgbs"] - _n
    y_g = np.arange(len(gd))
    axes[0].barh(y_g, gd["sum_exact_linear_shap"], color=PAL["clr"])
    for yi, (_, r) in enumerate(gd.iterrows()):
        axes[0].text(r["sum_exact_linear_shap"] + 0.15, yi, f"n={int(r['n_sgbs'])}\n({int(r['n_kit_risk_sgbs'])} flagged)", va="center", fontsize=7.6)
    axes[0].set_yticks(y_g)
    axes[0].set_yticklabels([GUILD_PLAIN.get(g, g.replace("_", " ")) for g in gd["guild"]], fontsize=8.2)
    axes[0].set_xlabel("Sum of exact linear SHAP values (log-odds)")
    axes[0].set_xlim(0, gd["sum_exact_linear_shap"].max() * 1.38)
    axes[0].set_title("A. Summed SHAP value by dairy guild\n(flagged = possible reagent contaminant)")

    # Panel B: Top 16 SGBs by exact linear SHAP with within-6-mixed consistency & kit-risk badge
    t16 = top_df.head(16).iloc[::-1].copy()
    y_t = np.arange(len(t16))
    cols_t = [
        "#8E44AD" if bool(r["is_kit_contaminant_risk"]) else (PAL["raw"] if r["lgo_coef_mean"] > 0 else PAL["past"])
        for _, r in t16.iterrows()
    ]
    axes[1].barh(y_t, t16["lgo_coef_mean"], xerr=t16["lgo_coef_std"], color=cols_t, capsize=2.5, alpha=0.9)
    axes[1].axvline(0.0, color="#333333", lw=1.0)
    sp_labels = []
    for _, r in t16.iterrows():
        sp = str(r["species"]).replace("_", " ")
        if len(sp) > 28:
            sp = sp[:26] + ".."
        tag = " (defect-study cohort)" if bool(r["is_kit_contaminant_risk"]) else (" (starter species)" if bool(r["is_starter_masked_ctrl"]) else "")
        sp_labels.append(f"{sp}{tag}")
        c_mix = int(r["mixed_studies_raw_gt_past"]) if r["lgo_coef_mean"] > 0 else int(r["mixed_studies_past_gt_raw"])
        x_txt = r["lgo_coef_mean"] + (r["lgo_coef_std"] + 0.02 if r["lgo_coef_mean"] >= 0 else -(r["lgo_coef_std"] + 0.02))
        ha = "left" if r["lgo_coef_mean"] >= 0 else "right"
        axes[1].text(x_txt, y_t[list(t16.index).index(r.name)], f"{c_mix}/6 mixed", va="center", ha=ha, fontsize=6.9)
    axes[1].set_yticks(y_t)
    axes[1].set_yticklabels(sp_labels, fontsize=7.5)
    n_lgo = int(json.loads((results_dir / "phase1_v3_results.json").read_text(encoding="utf-8"))["n_lab_groups"])
    axes[1].set_xlabel(f"Mean CLR coefficient over {n_lgo} LGO folds (+ raw milk / \u2212 pasteurized milk)")
    axes[1].set_xlim(-1.55, 1.65)
    axes[1].set_title("B. Top 16 SGBs (purple = defect-study cohort)")

    # Panel C: Ecological Co-Occurrence Null (Within Mixed 6-Studies Product-Level vs Full Cohort)
    sub_e = eco_df[eco_df["scope"] == "Mixed6Studies_Product"].set_index("stratum_value")
    raw_r = sub_e.loc["No"]
    past_r = sub_e.loc["Yes"]
    cats = ["L. rhamnosus", "E. coli", "S. aureus"]
    xe = np.arange(len(cats))
    axes[2].bar(xe - 0.18, [raw_r["prev_L_rhamnosus"]*100, raw_r["prev_E_coli"]*100, raw_r["prev_S_aureus"]*100], width=0.36, color=PAL["raw"], label=f"Raw-milk products (n={int(raw_r['n'])})")
    axes[2].bar(xe + 0.18, [past_r["prev_L_rhamnosus"]*100, past_r["prev_E_coli"]*100, past_r["prev_S_aureus"]*100], width=0.36, color=PAL["past"], label=f"Pasteurized-milk products (n={int(past_r['n'])})")
    axes[2].set_xticks(xe)
    axes[2].set_xticklabels(cats, fontsize=8.0, rotation=12, ha="right")
    axes[2].set_ylabel("Product-level prevalence (%)")
    axes[2].set_ylim(0, 72)
    axes[2].set_title(
        f"C. Co-occurrence null (within raw mixed products)\nE. coli OR={raw_r['fisher_Lrham_vs_Ecoli_or']:.2f} (p={raw_r['fisher_Lrham_vs_Ecoli_p']:.2f}) | S. aureus OR={raw_r['fisher_Lrham_vs_Saureus_or']:.2f} (p={raw_r['fisher_Lrham_vs_Saureus_p']:.2f})",
        fontsize=8.2,
    )
    axes[2].legend(loc="upper right", frameon=True, fontsize=7.6)

    fig.suptitle("Figure 5. Dairy microbial guilds, within-mixed-study consistency, possible-contaminant flags and ecological null")
    fig.tight_layout()
    save_fig(fig, fig_dir, "F5_dairy_guilds_and_biomarkers")


def write_tables(results_dir: Path, tab_dir: Path):
    # T1: Strict 21-study cohort summary
    audit = pd.read_csv(results_dir / "study_label_audit_20studies.csv")
    t1 = audit[[
        "dataset_name", "lab_group", "is_mixed_class", "n_samples", "n_products",
        "n_raw_samples", "n_past_samples", "n_raw_products", "n_past_products",
        "technologies", "starters", "accession_number", "prof_gouda_label_source_check"
    ]].copy()
    t1.to_csv(tab_dir / "T1_strict_20study_cohort.csv", index=False)
    (tab_dir / "T1_strict_20study_cohort.md").write_text(t1.to_markdown(index=False), encoding="utf-8")

    # T2: Primary confirmatory + key exploratory benchmark comparisons
    p1_del = pd.read_csv(results_dir / "phase1_v3_deltas.csv")
    p2_del = pd.read_csv(results_dir / "phase2_v3_deltas.csv")
    t2_p1 = p1_del[p1_del["combined_model"] == "Combined_Stack_CLR_Meta"][[
        "tier", "delta_metric", "is_primary_confirmatory", "n", "n_products",
        "auroc_b", "auroc_a", "delta_auroc", "ci_low", "ci_high", "p_boot", "p_holm_primary"
    ]].copy()
    t2_p1.insert(0, "source", "Phase1_Classical")
    t2_p2 = p2_del[p2_del["comparison"].str.startswith("WinOrConcede_")][[
        "tier", "comparison", "delta_metric", "auroc_b", "auroc_a",
        "delta_auroc", "ci_low", "ci_high", "p_boot", "p_holm_winorconcede_ws"
    ]].copy()
    t2 = pd.concat([t2_p1, t2_p2.rename(columns={"comparison": "combined_model", "p_holm_winorconcede_ws": "p_holm_primary"})], ignore_index=True)
    t2.to_csv(tab_dir / "T2_benchmark_primary_and_exploratory.csv", index=False)
    (tab_dir / "T2_benchmark_primary_and_exploratory.md").write_text(t2.round(4).to_markdown(index=False), encoding="utf-8")

    # T3: Conformal operating characteristics (Phase 1 + Phase 2 v2)
    c1 = pd.read_csv(results_dir / "phase1_conformal_v3.csv")
    c2 = pd.read_csv(results_dir / "phase2_v3_conformal.csv") if (results_dir / "phase2_v3_conformal.csv").exists() else pd.DataFrame()
    t3 = pd.concat([c1, c2], ignore_index=True)
    t3.to_csv(tab_dir / "T3_conformal_operating_characteristics.csv", index=False)
    (tab_dir / "T3_conformal_operating_characteristics.md").write_text(t3.round(4).to_markdown(index=False), encoding="utf-8")

    # T4: Top 25 SGBs with within-mixed-study prevalence & kit-risk flag
    top_df = pd.read_csv(results_dir / "phase1_top_sgbs_v3.csv")
    t4 = top_df.head(25)[[
        "species", "guild", "is_starter_masked_ctrl", "is_kit_contaminant_risk",
        "lgo_coef_mean", "lgo_coef_std", "lgo_sign_consistency", "exact_linear_shap",
        "mixed_6study_mean_prod_prev_raw", "mixed_6study_mean_prod_prev_past",
        "mixed_studies_raw_gt_past", "mixed_studies_past_gt_raw"
    ]].copy()
    t4.to_csv(tab_dir / "T4_top_sgbs_within_mixed_audit.csv", index=False)
    (tab_dir / "T4_top_sgbs_within_mixed_audit.md").write_text(t4.round(4).to_markdown(index=False), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results-dir", type=str, default=r"h:\Amin_gouda\results_v3")
    ap.add_argument("--fig-dir", type=str, default=r"h:\Amin_gouda\figures_v5")
    ap.add_argument("--tab-dir", type=str, default=r"h:\Amin_gouda\tables_v5")
    args = ap.parse_args()

    res_dir = Path(args.results_dir)
    fig_dir = Path(args.fig_dir)
    tab_dir = Path(args.tab_dir)
    fig_dir.mkdir(parents=True, exist_ok=True)
    tab_dir.mkdir(parents=True, exist_ok=True)

    make_f1_cohort_and_confounds(res_dir, fig_dir)
    make_f2_within_study_and_re_forest(res_dir, fig_dir)
    make_f3_ablations_and_dl_concede(res_dir, fig_dir)
    make_f4_conformal_lab_shift(res_dir, fig_dir)
    make_f5_dairy_guilds_and_biomarkers(res_dir, fig_dir)
    write_tables(res_dir, tab_dir)
    print(f"Generated 5 figures in {fig_dir} and 4 tables in {tab_dir}.")


if __name__ == "__main__":
    main()
