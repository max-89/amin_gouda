#!/usr/bin/env python3
"""
Rebuild P1, P2, P4 (optional), and P5 (supplement) at exact 190.0 mm print width,
with all text >= 7.0 pt, NO in-figure titles (panel letters A/B/C/D only on multi-panel
figures; none on P2/P5), Type-42 vector PDF + 600-DPI PNG, strictly following
H:\\Amin_gouda\\PAPER_v7_REWRITE\\new_figures_preview\\FIGURE_FIX_BRIEF.md.
"""

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Ellipse, FancyBboxPatch, Patch, Rectangle
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA

sys.path.insert(0, r"H:\Amin_gouda\v5_expanded")
import run_phase1_v5 as rp

OUT_DIR = Path(r"H:\Amin_gouda\PAPER_v7_REWRITE\new_figures_preview")
RES_DIR = Path(r"H:\Amin_gouda\results_v5")
DATA_DIR = Path(r"H:\Amin_gouda\ai_discussion\metadata_samples")
OVERRIDES_CSV = Path(r"H:\Amin_gouda\v5_expanded\v5_label_overrides.csv")

W_MM = 190.0
W_IN = W_MM / 25.4


def h_in(h_mm: float) -> float:
    return h_mm / 25.4


plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "mathtext.fontset": "custom",
    "mathtext.rm": "Arial",
    "mathtext.it": "Arial:italic",
    "mathtext.bf": "Arial:bold",
    "font.size": 8.0,
    "axes.labelsize": 8.0,
    "axes.labelcolor": "#1E293B",
    "xtick.labelsize": 7.4,
    "ytick.labelsize": 7.4,
    "xtick.color": "#334155",
    "ytick.color": "#334155",
    "legend.fontsize": 7.1,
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
    "clr": "#1D6FA5",
    "comb": "#1B7A68",
    "raw": "#B83A2D",
    "past": "#25668F",
    "defect": "#7D4E9F",
    "warn": "#D96B27",
    "abstain": "#E5B53B",
    "grid": "#CBD5E1",
}

HEAT_CMAP = LinearSegmentedColormap.from_list(
    "dairy_div", ["#25668F", "#6FA3C7", "#F7F4EA", "#DF816D", "#B83A2D"]
)

GUILD_COLORS = {
    "NSLAB": "#B83A2D",
    "Starters": "#D96B27",
    "Rind_Smear_Halotolerant": "#1B7A68",
    "Psychrotrophs_Enterobacterales": "#1D6FA5",
    "Staphylococci": "#7D4E9F",
    "Other": "#64748B",
}


def style_axes(ax, grid="y"):
    ax.set_axisbelow(True)
    if grid in ("x", "y", "both"):
        ax.grid(axis=grid, color=PAL["grid"], linestyle=":", linewidth=0.65, alpha=0.65)


def panel_letter(ax, letter: str, x=-0.10, y=1.03):
    ax.text(
        x, y, letter, transform=ax.transAxes,
        fontsize=10.5, fontweight="bold", color="#0F172A", va="bottom", ha="left",
    )


def save_exact(fig, stem: str):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_DIR / f"{stem}.png", dpi=600, facecolor="white")
    fig.savefig(OUT_DIR / f"{stem}.pdf", facecolor="white")
    plt.close(fig)


def fmt_species_tex(sp: str) -> str:
    clean = str(sp).replace("_group", "").replace("_", " ").strip()
    parts = clean.split(" ")
    if len(parts) >= 2:
        latin = r"\ ".join(parts[:2])
        rest = " " + " ".join(parts[2:]) if len(parts) > 2 else ""
        return rf"$\it{{{latin}}}${rest}"
    return clean


def one_way_r2(vec: np.ndarray, groups: np.ndarray) -> float:
    tss = float(((vec - vec.mean()) ** 2).sum())
    if tss <= 0:
        return 0.0
    wss = 0.0
    for g in np.unique(groups):
        v = vec[groups == g]
        wss += float(((v - v.mean()) ** 2).sum())
    return float(max(0.0, 1.0 - wss / tss))


def draw_cov_ellipse(ax, x, y, color, n_std=1.0, lw=1.6, ls="-"):
    if len(x) < 3:
        return
    cov = np.cov(x, y)
    vals, vecs = np.linalg.eigh(cov)
    order = vals.argsort()[::-1]
    vals, vecs = vals[order], vecs[:, order]
    theta = np.degrees(np.arctan2(*vecs[:, 0][::-1]))
    w, h = 2.0 * n_std * np.sqrt(np.maximum(vals, 1e-12))
    ell = Ellipse(
        xy=(np.mean(x), np.mean(y)),
        width=w, height=h, angle=theta,
        edgecolor=color, facecolor="none", lw=lw, ls=ls, zorder=4
    )
    ax.add_patch(ell)


# ---------------------------------------------------------------------------
# TASK 2: P1 PCA map stacked in 2 rows (A/B top, C/D bottom), stat boxes off data
# ---------------------------------------------------------------------------
def make_p1(meta_strict, X_strict, y_strict):
    keep = (X_strict > 0).sum(axis=0) >= 2
    X_sub = X_strict[:, keep]
    L = np.log(np.clip(X_sub, 0.0, None) + 1e-4)
    Z_ait = L - L.mean(axis=1, keepdims=True)

    richness = (X_strict > 0).sum(axis=1).astype(float)
    studies = meta_strict["dataset_name"].to_numpy()
    labs = meta_strict["lab_group"].to_numpy()
    techs = meta_strict["technology_of_production"].to_numpy()
    starters = meta_strict["starter_culture"].to_numpy()

    Z_sc = Z_ait.copy()
    for st in np.unique(studies):
        m = studies == st
        Z_sc[m] = Z_sc[m] - Z_sc[m].mean(axis=0, keepdims=True)

    pca_b = PCA(n_components=10, random_state=42).fit(Z_ait)
    S_b = pca_b.transform(Z_ait)
    pca_a = PCA(n_components=10, random_state=42).fit(Z_sc)
    S_a = pca_a.transform(Z_sc)

    mixed_set = {ds for ds, grp in meta_strict.groupby("dataset_name") if grp["pasteurization"].nunique() == 2}
    is_mixed = meta_strict["dataset_name"].isin(mixed_set).to_numpy()

    b_lab_r2_1 = one_way_r2(S_b[:, 0], labs) * 100.0
    b_lab_r2_2 = one_way_r2(S_b[:, 1], labs) * 100.0
    b_r_rich = float(np.corrcoef(S_b[:, 0], richness)[0, 1])

    a_milk_r2_1 = one_way_r2(S_a[is_mixed, 0], y_strict[is_mixed]) * 100.0
    a_milk_r2_2 = one_way_r2(S_a[is_mixed, 1], y_strict[is_mixed]) * 100.0
    a_milk_r2_3 = one_way_r2(S_a[is_mixed, 2], y_strict[is_mixed]) * 100.0
    a_r_rich = float(np.corrcoef(S_a[:, 0], richness)[0, 1])

    fig = plt.figure(figsize=(W_IN, h_in(188.0)))

    # Top row: A (Before centering) + B (After study centering)
    # Reserve clear strip ABOVE plots (y=0.90..0.985) for compact summary text (NO stat box over data!)
    # and clear strip BELOW plots (y=0.415..0.495) for legends!
    gs_top = fig.add_gridspec(1, 2, wspace=0.22, left=0.095, right=0.975, top=0.890, bottom=0.545)
    ax1 = fig.add_subplot(gs_top[0, 0])
    style_axes(ax1, "both")

    lab_counts = pd.Series(labs).value_counts()
    top_labs = lab_counts.head(8).index.tolist()
    if "SaakC_2023" not in top_labs:
        top_labs.append("SaakC_2023")
    lab_palette = {
        "UNINA": "#1D6FA5",
        "GardonH_2025": "#D96B27",
        "FontanaF_2023": "#8C564B",
        "FalardeauJ_2023": "#1B7A68",
        "WalshAM_2020": "#7D4E9F",
        "BertuzziAS_2018": "#D4A017",
        "SantAnnaMF_2025": "#17A2B8",
        "WolfeBE_2014": "#B83A2D",
        "SaakC_2023": "#C2185B",
    }
    lab_short = {
        "UNINA": "UNINA (n = 373)",
        "GardonH_2025": "GardonH_2025 (n = 132)",
        "FontanaF_2023": "FontanaF_2023 (n = 128)",
        "FalardeauJ_2023": "FalardeauJ_2023 (n = 56)",
        "WalshAM_2020": "WalshAM_2020 (n = 55)",
        "BertuzziAS_2018": "BertuzziAS_2018 (n = 42)",
    }

    other_mask = ~np.isin(labs, top_labs)
    for y_val, marker, alpha in [(1, "o", 0.55), (0, "^", 0.72)]:
        m = other_mask & (y_strict == y_val)
        if m.any():
            ax1.scatter(S_b[m, 0], S_b[m, 1], c="#9AA5B1", marker=marker, s=16, alpha=alpha,
                        edgecolors="white", linewidths=0.3, zorder=2)
    for lb in top_labs:
        col = lab_palette[lb]
        for y_val, marker in [(1, "o"), (0, "^")]:
            m = (labs == lb) & (y_strict == y_val)
            if m.any():
                ax1.scatter(S_b[m, 0], S_b[m, 1], c=col, marker=marker, s=18 if y_val == 1 else 22,
                            alpha=0.72, edgecolors="white", linewidths=0.3, zorder=3)

    centroid_offsets = {
        "UNINA": (2.5, 11.0),
        "GardonH_2025": (-1.5, 5.5),
        "FontanaF_2023": (2.5, -7.0),
        "FalardeauJ_2023": (1.5, 6.0),
        "WalshAM_2020": (-11.0, 9.5),
        "BertuzziAS_2018": (-4.5, -5.0),
    }
    for lb, (dx, dy) in centroid_offsets.items():
        m = labs == lb
        cx, cy = S_b[m, 0].mean(), S_b[m, 1].mean()
        short_lbl = lb.replace("_20", " '")
        ax1.text(
            cx + dx, cy + dy, short_lbl, fontsize=7.0, fontweight="bold",
            color=lab_palette[lb], ha="center", va="center", zorder=6,
            bbox=dict(boxstyle="round,pad=0.18", fc="white", ec=lab_palette[lb], lw=0.7, alpha=0.92),
        )

    ax1.axhline(0, color="#94A3B8", lw=0.7, ls="--", zorder=1)
    ax1.axvline(0, color="#94A3B8", lw=0.7, ls="--", zorder=1)
    ax1.set_ylim(-38, 35)
    ax1.set_xlabel(f"PC1 ({pca_b.explained_variance_ratio_[0]*100:.1f}% variance)", fontsize=8.0)
    ax1.set_ylabel(f"PC2 ({pca_b.explained_variance_ratio_[1]*100:.1f}% variance)", fontsize=8.0)
    # Clean summary box strictly ABOVE plot frame (never overlapping scatter dots!)
    ax1.text(
        0.02, 1.03,
        f"Before study centering (Aitchison CLR)\n"
        f"Lab R\u00b2: PC1 = {b_lab_r2_1:.1f}%, PC2 = {b_lab_r2_2:.1f}%  |  r(PC1, richness) = {b_r_rich:+.2f}",
        transform=ax1.transAxes, va="bottom", ha="left", fontsize=7.0, color="#1E293B",
        bbox=dict(boxstyle="round,pad=0.25", fc="#F8FAFC", ec="#CBD5E1", lw=0.75),
    )
    panel_letter(ax1, "A", x=-0.16, y=1.15)

    # Panel B: After study centering
    ax2 = fig.add_subplot(gs_top[0, 1])
    style_axes(ax2, "both")
    m_sc = ~is_mixed
    ax2.scatter(S_a[m_sc, 0], S_a[m_sc, 1], c="#CBD5E1", s=14, alpha=0.45, zorder=1)
    m_mix_p = is_mixed & (y_strict == 0)
    m_mix_r = is_mixed & (y_strict == 1)
    ax2.scatter(S_a[m_mix_r, 0], S_a[m_mix_r, 1], c=PAL["raw"], marker="o", s=18, alpha=0.52,
                edgecolors="white", linewidths=0.3, zorder=2)
    ax2.scatter(S_a[m_mix_p, 0], S_a[m_mix_p, 1], c=PAL["past"], marker="^", s=22, alpha=0.75,
                edgecolors="white", linewidths=0.3, zorder=3)
    draw_cov_ellipse(ax2, S_a[m_mix_r, 0], S_a[m_mix_r, 1], PAL["raw"], n_std=1.0, lw=1.6)
    draw_cov_ellipse(ax2, S_a[m_mix_p, 0], S_a[m_mix_p, 1], PAL["past"], n_std=1.0, lw=1.6, ls="--")
    for mask_c, col in [(m_mix_r, PAL["raw"]), (m_mix_p, PAL["past"])]:
        ax2.scatter(S_a[mask_c, 0].mean(), S_a[mask_c, 1].mean(), c=col, marker="D", s=55,
                    edgecolors="white", linewidths=1.1, zorder=6)

    ax2.axhline(0, color="#94A3B8", lw=0.7, ls="--", zorder=1)
    ax2.axvline(0, color="#94A3B8", lw=0.7, ls="--", zorder=1)
    ax2.set_xlabel(f"PC1 ({pca_a.explained_variance_ratio_[0]*100:.1f}% variance)", fontsize=8.0)
    ax2.set_ylabel(f"PC2 ({pca_a.explained_variance_ratio_[1]*100:.1f}% variance)", fontsize=8.0)
    ax2.text(
        0.02, 1.03,
        f"After study centering: Lab R\u00b2 = 0.0%  |  r(PC1, rich.) = {a_r_rich:+.2f}\n"
        f"Unsup. Milk R\u00b2 (PC1/2/3): {a_milk_r2_1:.1f}%/{a_milk_r2_2:.1f}%/{a_milk_r2_3:.1f}% | Sup. LGO: 0.6346",
        transform=ax2.transAxes, va="bottom", ha="left", fontsize=7.0, color="#1E293B",
        bbox=dict(boxstyle="round,pad=0.25", fc="#F8FAFC", ec="#CBD5E1", lw=0.75),
    )
    panel_letter(ax2, "B", x=-0.16, y=1.15)

    # Dedicated legend strip between top row and bottom row (zero overlap with scatter points!)
    gs_leg = fig.add_gridspec(1, 2, wspace=0.02, left=0.02, right=0.985, top=0.495, bottom=0.405, width_ratios=[1.25, 1.0])
    ax_la = fig.add_subplot(gs_leg[0, 0])
    ax_la.axis("off")
    leg_a = [
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#334155", markersize=5.2, label="Raw (n = 656)"),
        Line2D([0], [0], marker="^", color="w", markerfacecolor="#334155", markersize=5.2, label="Past. (n = 246)"),
    ] + [
        # legend generated from the plotted set (edited 2026-12-15: all colored labs keyed, gray count computed)
        Patch(facecolor=lab_palette[lb], label=f"{lb} (n = {int(lab_counts[lb])})")
        for lb in top_labs
    ] + [Patch(facecolor="#9AA5B1",
               label=f"Other {len(set(labs)) - len(top_labs)} labs (n = {int(other_mask.sum())})")]
    ax_la.legend(handles=leg_a, loc="center", fontsize=7.0, ncol=3, columnspacing=0.6, handletextpad=0.35, handlelength=1.1, borderpad=0.35, frameon=True)

    ax_lb = fig.add_subplot(gs_leg[0, 1])
    ax_lb.axis("off")
    leg_b = [
        Line2D([0], [0], marker="o", color="w", markerfacecolor=PAL["raw"], markersize=5.5, label="Mixed-study Raw"),
        Line2D([0], [0], marker="^", color="w", markerfacecolor=PAL["past"], markersize=5.5, label="Mixed-study Past."),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#CBD5E1", markersize=5.2, label="Single-class (n = 262)"),
        Line2D([0], [0], color=PAL["raw"], lw=1.6, label="1-SD ellipse / diamond mean"),
    ]
    ax_lb.legend(handles=leg_b, loc="center", fontsize=7.0, ncol=2, columnspacing=0.9, handletextpad=0.5, frameon=True)

    # Bottom row: C (Eigenspectrum bars) + D (Factor R2 heatmap table)
    gs_bot = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.15], wspace=0.34, left=0.095, right=0.925, top=0.360, bottom=0.070)

    ax3 = fig.add_subplot(gs_bot[0, 0])
    style_axes(ax3, "y")
    pcs = np.arange(1, 11)
    ax3.bar(pcs - 0.18, pca_b.explained_variance_ratio_ * 100, width=0.35, color=PAL["clr"], label="Before centering")
    ax3.bar(pcs + 0.18, pca_a.explained_variance_ratio_ * 100, width=0.35, color=PAL["comb"], alpha=0.88, label="After study centering")
    ax3.set_xticks(pcs)
    ax3.set_xticklabels([f"PC{i}" for i in pcs], fontsize=7.0, rotation=48, ha="right")
    ax3.set_ylabel("Variance explained (%)", fontsize=8.0)
    ax3.set_xlabel("Principal component", fontsize=8.0)
    ax3.set_ylim(0, 14.5)
    ax3.legend(loc="upper right", fontsize=7.1, frameon=True)
    panel_letter(ax3, "C", x=-0.18, y=1.03)

    ax4 = fig.add_subplot(gs_bot[0, 1])
    factors = [
        ("Lab group", lambda i: one_way_r2(S_b[:, i], labs)),
        ("Curd tech.", lambda i: one_way_r2(S_b[:, i], techs)),
        ("Starter", lambda i: one_way_r2(S_b[:, i], starters)),
        ("Richness (r\u00b2)", lambda i: float(np.corrcoef(S_b[:, i], richness)[0, 1] ** 2)),
        ("Milk status", lambda i: one_way_r2(S_b[:, i], y_strict)),
    ]
    mat_r2 = np.zeros((len(factors), 10))
    for r_i, (_, fn) in enumerate(factors):
        for c_i in range(10):
            mat_r2[r_i, c_i] = fn(c_i) * 100.0

    r2_cmap = LinearSegmentedColormap.from_list("r2_seq", ["#F8FAFC", "#A6CEE3", "#1D6FA5", "#0B3B60"])
    im = ax4.imshow(mat_r2, cmap=r2_cmap, vmin=0, vmax=55, aspect="auto")
    ax4.set_xticks(np.arange(10))
    ax4.set_xticklabels([f"PC{i}" for i in pcs], fontsize=7.0, rotation=48, ha="right")
    ax4.set_yticks(np.arange(len(factors)))
    ax4.set_yticklabels([f[0] for f in factors], fontsize=7.3)
    ax4.set_xlabel("Principal component (before centering)", fontsize=8.0)
    for sp in ("top", "right"):
        ax4.spines[sp].set_visible(False)
    for r_i in range(mat_r2.shape[0]):
        for c_i in range(mat_r2.shape[1]):
            val = mat_r2[r_i, c_i]
            txt_col = "white" if val >= 28 else "#1E293B"
            ax4.text(c_i, r_i, f"{val:.0f}", ha="center", va="center", fontsize=7.0,
                     color=txt_col, fontweight="bold" if val >= 15 else "normal")
    cax = fig.add_axes([0.938, 0.070, 0.015, 0.290])
    cbar = fig.colorbar(im, cax=cax)
    cbar.set_label("Factor R\u00b2 (%)", fontsize=7.5)
    cbar.ax.tick_params(labelsize=7.0)
    panel_letter(ax4, "D", x=-0.22, y=1.03)

    save_exact(fig, "P1_community_map_and_eigenspectrum")


# ---------------------------------------------------------------------------
# TASK 3: P2 Taxon x 10 mixed studies heatmap (no title, un-overlapped rotated labels,
# hatched/greyed <5-key-per-class studies, clipped +/-75 extend arrows)
# ---------------------------------------------------------------------------
def make_p2(meta_strict, X_strict, y_strict, all_sgbs):
    top_df = pd.read_csv(RES_DIR / "phase1_top_sgbs_v3.csv")
    side_t = pd.read_csv(RES_DIR / "a_taxa_within_cell_v5.csv")
    cell_diff_map = {
        r["species"]: (float(r["diff_pairweighted_all"]), int(r["cells_raw_gt_past"]), int(r["cells_past_gt_raw"]))
        for _, r in side_t.iterrows()
    }

    study_rows = []
    for ds, grp in meta_strict.groupby("dataset_name"):
        if grp["pasteurization"].nunique() == 2:
            nr = int((grp["pasteurization"] == "No").sum())
            np_s = int((grp["pasteurization"] == "Yes").sum())
            kr = int(grp.loc[grp["pasteurization"] == "No", "prod_key"].nunique())
            kp = int(grp.loc[grp["pasteurization"] == "Yes", "prod_key"].nunique())
            low_keys = (kr < 5) or (kp < 5)
            study_rows.append({
                "dataset_name": ds, "nr": nr, "np": np_s,
                "kr": kr, "kp": kp, "pairs": nr * np_s, "low_keys": low_keys
            })
    # Put well-powered (>=5 keys in both classes) studies on left, <5-key-in-either-class studies on right
    study_df = pd.DataFrame(study_rows).sort_values(["low_keys", "pairs"], ascending=[True, False]).reset_index(drop=True)
    mixed_studies = study_df["dataset_name"].tolist()
    assert len(mixed_studies) == 10
    n_well = int((~study_df["low_keys"]).sum())
    assert n_well == 4

    picked_sgbs = top_df.head(16)["sgb"].tolist()
    for extra_sp in ["Lacticaseibacillus_rhamnosus", "Schleiferilactobacillus_harbinensis"]:
        match_rows = top_df[top_df["species"] == extra_sp]
        if len(match_rows) > 0:
            s_id = match_rows.iloc[0]["sgb"]
            if s_id not in picked_sgbs:
                picked_sgbs.append(s_id)
    sub_top = top_df[top_df["sgb"].isin(picked_sgbs)].copy()
    sub_top["net_dir"] = sub_top["mixed_studies_raw_gt_past"] - sub_top["mixed_studies_past_gt_raw"]
    sub_top = sub_top.sort_values(["net_dir", "mixed_6study_prod_prev_diff", "exact_linear_shap"], ascending=[False, False, False]).reset_index(drop=True)
    sp_counts = sub_top["species"].value_counts()

    n_rows = len(sub_top)
    n_cols = len(mixed_studies)
    diff_mat = np.zeros((n_rows, n_cols))
    both_zero_mat = np.zeros((n_rows, n_cols), dtype=bool)
    sgb_to_col = {s: i for i, s in enumerate(all_sgbs)}

    prod_meta = meta_strict[["dataset_name", "prod_key", "pasteurization"]].copy()
    prod_meta["y_raw"] = y_strict

    for ri, row in sub_top.iterrows():
        cidx = sgb_to_col[row["sgb"]]
        x_bin = X_strict[:, cidx] > 0
        r_gt_check, p_gt_check = 0, 0
        for ci, ds in enumerate(mixed_studies):
            m = (prod_meta["dataset_name"] == ds).to_numpy()
            df_s = prod_meta[m]
            xs = x_bin[m]
            ks = df_s["prod_key"].to_numpy()
            ys = df_s["y_raw"].to_numpy()
            rp_u = df_s.loc[ys == 1, "prod_key"].unique()
            pp_u = df_s.loc[ys == 0, "prod_key"].unique()
            r_prev = float(np.mean([xs[(ks == p) & (ys == 1)].any() for p in rp_u]))
            p_prev = float(np.mean([xs[(ks == p) & (ys == 0)].any() for p in pp_u]))
            d = (r_prev - p_prev) * 100.0
            diff_mat[ri, ci] = d
            if r_prev == 0.0 and p_prev == 0.0:
                both_zero_mat[ri, ci] = True
            if r_prev > p_prev + 1e-9:
                r_gt_check += 1
            elif p_prev > r_prev + 1e-9:
                p_gt_check += 1
        assert r_gt_check == int(row["mixed_studies_raw_gt_past"])
        assert p_gt_check == int(row["mixed_studies_past_gt_raw"])

    fig = plt.figure(figsize=(W_IN, h_in(172.0)))
    ax = fig.add_axes([0.335, 0.275, 0.435, 0.605])

    # Mask <5-key columns in imshow so they NEVER carry dark red/blue extremes; paint them hatched pale grey!
    plot_mat = diff_mat.copy()
    low_mask = study_df["low_keys"].to_numpy()
    # colours kept in low-key columns; a light hatch marks them (edited)
    cmap_plot = HEAT_CMAP.copy()
    cmap_plot.set_bad(color="#F1F5F9")

    im = ax.imshow(plot_mat, cmap=cmap_plot, vmin=-75, vmax=75, aspect="auto", zorder=1)

    # Overlay subtle diagonal hatch rectangles on <5-key columns
    for ci in np.where(low_mask)[0]:
        for ri in range(n_rows):
            rect = Rectangle(
                (ci - 0.5, ri - 0.5), 1.0, 1.0,
                facecolor="none", edgecolor="#FFFFFF", hatch="///", linewidth=0.0, alpha=0.55, zorder=2
            )
            ax.add_patch(rect)

    # White cell borders and clean group divider after column 3 (4th study)
    ax.set_xticks(np.arange(-0.5, n_cols, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, n_rows, 1), minor=True)
    ax.grid(which="minor", color="white", linestyle="-", linewidth=1.2, zorder=3)
    ax.tick_params(which="minor", bottom=False, left=False)
    ax.axvline(n_well - 0.5, color="#1E293B", lw=1.8, zorder=4)
    for sp in ("top", "right", "left", "bottom"):
        ax.spines[sp].set_visible(False)

    # Cell numbers (>=7.0 pt)
    for ri in range(n_rows):
        for ci in range(n_cols):
            val = diff_mat[ri, ci]
            is_low = bool(low_mask[ci])
            if both_zero_mat[ri, ci]:
                ax.text(ci, ri, "\u00b7", ha="center", va="center", fontsize=8.0, color="#64748B", zorder=5)
            else:
                txt = f"{val:+.0f}" if abs(val) >= 0.5 else "0"
                tcol = "white" if abs(val) >= 44 else ("#334155" if is_low else "#0F172A")
                ax.text(ci, ri, txt, ha="center", va="center", fontsize=7.0, color=tcol,
                        fontweight="bold" if (not is_low and abs(val) >= 25) else "normal", zorder=5)

    # Group braces/headers cleanly above heatmap
    ax.text(1.5, -0.78, "\u22655 keys/class", ha="center", va="bottom", fontsize=7.2, fontweight="bold", color="#0F172A", clip_on=False)
    ax.text(6.5, -0.78, "<5 keys in \u22651 class (hatched)", ha="center", va="bottom", fontsize=7.2, fontweight="bold", color="#475569", clip_on=False)

    # Single-line rotated study headers (zero overlap!)
    col_labels = []
    for _, sr in study_df.iterrows():
        ds = (
            sr["dataset_name"]
            .replace("MASTER_WP4_UNINA_1", "MASTER_UNINA_1")
            .replace("CM_UNINA_FFOOD", "CM_FFOOD")
            .replace("_20", "'")
            .replace("_xxxx", "")
        )
        col_labels.append(f"{ds} ({sr['kr']}/{sr['kp']})")
    ax.set_xticks(np.arange(n_cols))
    ax.set_xticklabels(col_labels, rotation=58, ha="right", fontsize=7.0)

    # Y axis species labels + guild marker dot
    y_labels = []
    for ri, row in sub_top.iterrows():
        sp_tex = fmt_species_tex(row["species"])
        sgb_tag = f" ({row['sgb'].split('|t__')[-1]})" if sp_counts[row["species"]] > 1 else ""
        tag = ""
        if row["species"] == "Thermus_thermophilus":
            tag = " [defect]"
        elif bool(row["is_starter_masked_ctrl"]):
            tag = " [starter]"
        y_labels.append(f"{sp_tex}{sgb_tag}{tag}")
        gcol = GUILD_COLORS.get(row["guild"], "#64748B")
        ax.scatter(-0.78, ri, s=34, color=gcol, clip_on=False, zorder=6)

    ax.set_yticks(np.arange(n_rows))
    ax.set_yticklabels(y_labels, fontsize=7.2)
    ax.tick_params(axis="y", pad=12)

    # Right summary columns in axes-x coordinates > n_cols - 0.5 (reserved right figure space!)
    ax.text(n_cols - 0.25, -0.78, "Mixed", ha="left", va="bottom", fontsize=7.0, fontweight="bold", color="#1E293B", clip_on=False)
    ax.text(n_cols + 1.45, -0.78, "14-Cell \u0394", ha="left", va="bottom", fontsize=7.0, fontweight="bold", color="#1E293B", clip_on=False)
    for ri, row in sub_top.iterrows():
        rg = int(row["mixed_studies_raw_gt_past"])
        pg = int(row["mixed_studies_past_gt_raw"])
        mix_str = f"{rg}/10 vs {pg}"
        m_col = PAL["raw"] if (rg >= 4 and pg == 0) else ("#0F172A" if rg > pg else PAL["past"])
        ax.text(n_cols - 0.25, ri, mix_str, ha="left", va="center", fontsize=7.0,
                fontweight="bold" if (rg >= 4 and pg == 0) else "normal", color=m_col, clip_on=False)
        if row["species"] in cell_diff_map:
            cd, cr, cp = cell_diff_map[row["species"]]
            c_str = f"{cd:+.3f} ({cr}/{cp})" if (cr + cp > 0) else "0.000"
            c_col = PAL["raw"] if cd > 0.05 else (PAL["past"] if cd < -0.01 else "#475569")
        else:
            c_str, c_col = "\u2014", "#64748B"
        ax.text(n_cols + 1.45, ri, c_str, ha="left", va="center", fontsize=7.0,
                fontweight="bold" if abs(cell_diff_map.get(row["species"], (0, 0, 0))[0]) >= 0.20 else "normal",
                color=c_col, clip_on=False)

    ax.set_xlim(-0.5, n_cols - 0.5)

    # Clipped +/-75 colorbar with extend="both" arrows
    cax = fig.add_axes([0.335, 0.062, 0.435, 0.021])
    cbar = fig.colorbar(im, cax=cax, orientation="horizontal", extend="both")
    cbar.set_label("Prevalence diff. Raw \u2212 Past. (%) [clipped at \u00b175]", fontsize=7.4)
    cbar.set_ticks([-75, -50, -25, 0, 25, 50, 75])
    cbar.ax.tick_params(labelsize=7.0)

    # Guild legend cleanly across top
    guild_handles = [
        Patch(facecolor=GUILD_COLORS["NSLAB"], label="NSLAB"),
        Patch(facecolor=GUILD_COLORS["Starters"], label="Starters"),
        Patch(facecolor=GUILD_COLORS["Rind_Smear_Halotolerant"], label="Rind/Smear"),
        Patch(facecolor=GUILD_COLORS["Psychrotrophs_Enterobacterales"], label="Psychro./Enterobact."),
        Patch(facecolor=GUILD_COLORS["Other"], label="Other"),
        Patch(facecolor="#EDF2F7", edgecolor="#CBD5E1", hatch="///", label="<5 keys in a class"),
    ]
    fig.legend(handles=guild_handles, loc="upper center", bbox_to_anchor=(0.50, 0.990), ncol=3, fontsize=7.0, frameon=True)

    save_exact(fig, "P2_taxon_by_study_heatmap")


# ---------------------------------------------------------------------------
# TASK 4: P4 (optional) - remove 8 non-paper numbers & cooked/pasta-filata bars
# ---------------------------------------------------------------------------
def make_p4():
    p1 = pd.read_csv(RES_DIR / "phase1_v3_summary.csv")

    def get_val(tier, model, col="within_study_auroc"):
        sub = p1[(p1["tier"] == tier) & (p1["model"] == model)]
        assert len(sub) == 1
        return float(sub.iloc[0][col])

    fig = plt.figure(figsize=(W_IN, h_in(108.0)))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.12, 1.0], wspace=0.28, left=0.09, right=0.975, top=0.84, bottom=0.22)

    # Panel A: Uncooked (n = 277) and Semi-cooked (n = 78) ONLY; all values in MS §3.2 L148
    ax1 = fig.add_subplot(gs[0, 0])
    style_axes(ax1, "y")
    regimes_a = [
        ("Uncooked\n(n = 277)", "Tier3_LeaveLabOut_Tech_Uncooked"),
        ("Semi-cooked\n(n = 78)", "Tier3_LeaveLabOut_Tech_Semicooked"),
    ]
    models_a = [
        ("Gauge_Metadata", "Declared recipe only", PAL["meta"]),
        ("Bio_CLR_LogReg", "Microbiome CLR", PAL["clr"]),
        ("Combined_Stack_CLR_Meta", "Learned stacking", PAL["comb"]),
    ]
    x = np.arange(len(regimes_a))
    w = 0.24
    for mi, (mk, mlbl, col) in enumerate(models_a):
        vals = [get_val(tk, mk, "within_study_auroc") for _, tk in regimes_a]
        bars = ax1.bar(x + (mi - 1) * w, vals, width=w, color=col, edgecolor="white", linewidth=0.5, label=mlbl, zorder=3)
        for b in bars:
            v = b.get_height()
            ax1.text(b.get_x() + b.get_width() / 2, v + 0.015, f"{v:.3f}", ha="center", va="bottom",
                     fontsize=7.2, fontweight="bold" if mi == 1 else "normal", color="#0F172A")
    ax1.axhline(0.50, color="#64748B", lw=1.0, ls="--", zorder=2)
    ax1.set_xticks(x)
    ax1.set_xticklabels([r[0] for r in regimes_a], fontsize=7.6)
    ax1.set_ylim(0.0, 1.00)
    ax1.set_ylabel("Within-study LGO AUROC", fontsize=8.0)
    ax1.legend(loc="lower center", bbox_to_anchor=(0.50, 1.02), ncol=2, fontsize=7.0, frameon=True)
    panel_letter(ax1, "A", x=-0.18, y=1.10)

    # Note omitted strata strictly using MS §3.2 L148 numbers only
    fig.text(
        0.045, 0.035,
        "Omitted from bars: Cooked curd (n = 186, 0 mixed studies; 0.998 pooled);\n"
        "Pasta filata (n = 96; 0.870 pooled; 9 within-study pairs: CLR 0.000, stack 0.222).",
        fontsize=7.0, color="#334155",
    )

    # Panel B: Core -> Rind (n = 218) and Rind -> Core (n = 623) using ONLY MS §3.2 L148 numbers
    # Verified MS §3.2 L148: Core->Rind: CLR 0.8520 (0.8351 pooled; stack 0.8780)
    # Verified MS §3.2 L148: Rind->Core: CLR 0.6802 (0.5966 pooled; stack 0.7597)
    ax2 = fig.add_subplot(gs[0, 1])
    style_axes(ax2, "y")
    comps = [
        ("Core \u2192 Rind\n(n = 218 rind)", "Tier3_Core_to_Rind"),
        ("Rind \u2192 Core\n(n = 623 core)", "Tier3_Rind_to_Core"),
    ]
    comp_bars = [
        ("Bio_CLR_LogReg", "within_study_auroc", "CLR (within-study)", PAL["clr"]),
        ("Combined_Stack_CLR_Meta", "within_study_auroc", "Stack (within-study)", PAL["comb"]),
        ("Bio_CLR_LogReg", "auroc", "CLR (pooled)", "#94A3B8"),
    ]
    xc = np.arange(len(comps))
    wc = 0.24
    for mi, (mk, sc, lbl, col) in enumerate(comp_bars):
        vals = [get_val(tk, mk, sc) for _, tk in comps]
        bars = ax2.bar(xc + (mi - 1) * wc, vals, width=wc, color=col, edgecolor="white", linewidth=0.5, label=lbl, zorder=3)
        for b in bars:
            v = b.get_height()
            ax2.text(b.get_x() + b.get_width() / 2, v + 0.015, f"{v:.3f}", ha="center", va="bottom",
                     fontsize=7.2, fontweight="bold" if mi == 0 else "normal", color="#0F172A")
    ax2.axhline(0.50, color="#64748B", lw=1.0, ls="--", zorder=2)
    ax2.set_xticks(xc)
    ax2.set_xticklabels([c[0] for c in comps], fontsize=7.6)
    ax2.set_ylim(0.0, 1.00)
    ax2.set_ylabel("AUROC", fontsize=8.0)
    ax2.legend(loc="lower center", bbox_to_anchor=(0.50, 1.02), ncol=2, fontsize=7.0, frameon=True)
    panel_letter(ax2, "B", x=-0.18, y=1.10)

    save_exact(fig, "P4_where_it_works_thermal_compartment")


# ---------------------------------------------------------------------------
# TASK 5: P5 BioSample flowchart (Supplement only; fix arrows; no title)
# ---------------------------------------------------------------------------
def make_p5():
    fig = plt.figure(figsize=(W_IN, h_in(146.0)))
    ax = fig.add_axes([0.01, 0.01, 0.98, 0.98])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 77)
    ax.axis("off")

    def fbox(x, y, w, h, title, lines, edge="#1D6FA5", fill="#F8FAFC", step=2.7):
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.35,rounding_size=0.9",
                           facecolor=fill, edgecolor=edge, linewidth=1.3, zorder=2)
        ax.add_patch(p)
        ax.text(x + w / 2, y + h - 1.8, title, ha="center", va="center", fontsize=7.8,
                fontweight="bold", color="#0F172A", zorder=4)
        ty = y + h - 4.3
        for ln in lines:
            ax.text(x + w / 2, ty, ln, ha="center", va="center", fontsize=7.0, color="#1E293B", zorder=4)
            ty -= step

    # Left Lane: Strict binary cohort (954 -> BioSample fixes -> -52 exclusions -> N = 902)
    fbox(1.5, 64.5, 61.0, 10.2,
         "cFMD v1.3.2 Binary Records: 790 Profiles",
         [
             "Labeled raw or pasteurized in cFMD; 1 unverified study omitted",
             "(BuzzancaD_2024, PRJNA1160470); MetaPhlAn 4 SGB profiles",
         ], edge="#1D6FA5", fill="#EFF6FF")

    fbox(1.5, 45.2, 61.0, 15.8,
         "Audit of 4 Cohorts: 790 + 164 = 954 Candidates",
         [
             "2 omitted mixed studies recovered (+164 profiles):",
             "  \u2022 GardonH_2025 (PRJEB64630): +132 (excl. 9 milk, 2 thermized, 1 unspec.)",
             "  \u2022 SantAnnaMF_2025 (PRJNA1162899): +32 (Cheeses C, W raw vs. P past.)",
             "2 mislabeled cohorts corrected (22 mislabeled raw profiles relabeled):",
             "  \u2022 FalardeauJ_2023 (PRJNA863305): 16 raw (4 keys) / 40 past. (11 keys)",
             "  \u2022 SaakC_2023 (PRJNA778418): 6 raw (Cheese C) / 12 past. (Cheeses A, B)",
         ], edge="#1B7A68", fill="#ECFDF5", step=2.15)

    fbox(1.5, 29.0, 61.0, 12.6,
         "Binary Exclusions: 954 − 52 = 902",
         [
             "\u2022 36 PfeferT_xxxx (PRJNA430402): E. coli-spiked enrichment broths",
             "\u2022 13 raw-labeled thermized samples (12 MASTER_WP4_UNINA_2, 1 WolfeBE_2014)",
             "\u2022 3 unmatched CM_UNINA_FFOOD records (FFOOD_301, FFOOD_303, FFOOD_305)",
         ], edge="#B83A2D", fill="#FEF2F2", step=2.5)

    fbox(1.5, 8.2, 61.0, 17.2,
         "Final Strict Benchmark Cohort: N = 902 Metagenomes",
         [
             "656 raw milk  |  246 pasteurized milk  |  2,822 union SGBs (1,406 non-zero)",
             "22 studies \u2192 18 lab groups (5 UNINA merged, n = 373, blocking facility leakage)",
             "7 mixed labs (10 mixed studies, n = 640, 6,811 pairs)  |  12 single-class (n = 262)",
             "552 product keys (207 unnamed sample-ID fallbacks)  |  77 opt. thermization",
             "Complete metadata subset: n = 445 (199 keys)  |  14 matched cells: 2,901 pairs",
         ], edge="#0F172A", fill="#F8FAFC", step=2.45)

    # Right Lane: Optional-treatment PDO records (201 -> -1 missing -> n = 200)
    fbox(66.0, 64.5, 32.5, 10.2,
         "Optional-Treatment PDOs: 201",
         [
             "cFMD pasteurization = Facoltative",
             "(PDO rules permit raw or past.)",
         ], edge="#7D4E9F", fill="#F5F3FF")

    fbox(66.0, 45.2, 32.5, 12.0,
         "Profile Screening (\u22121 excluded)",
         [
             "\u2022 1 record lacked MetaPhlAn 4",
             "  profile (CM_UNINA_FFOOD",
             "  FFOOD_293)",
         ], edge="#B83A2D", fill="#FEF2F2", step=2.5)

    fbox(66.0, 8.2, 32.5, 25.0,
         "External PDO Probe: n = 200",
         [
             "103 raw-declared  |  97 past.",
             "Pre-specified out-of-sample probe",
             "181 from strict-cohort labs",
             "  (scored strictly leave-lab-out",
             "  at conformal \u03b1 = 0.10)",
             "19 unseen DecadtH_2024 Gouda",
             "  (pasteurized; 18 of 19 abstained)",
         ], edge="#7D4E9F", fill="#F5F3FF", step=2.7)

    # Arrows matching exact logical flow in Brief Task 5:
    # Left flow: 954 -> Audit -> -52 exclusions -> Final N = 902
    ax.annotate("", xy=(32.0, 61.3), xytext=(32.0, 64.2), arrowprops=dict(arrowstyle="-|>", lw=1.6, color="#1B7A68"))
    ax.annotate("", xy=(32.0, 41.9), xytext=(32.0, 44.9), arrowprops=dict(arrowstyle="-|>", lw=1.6, color="#B83A2D"))
    ax.annotate("", xy=(32.0, 25.7), xytext=(32.0, 28.7), arrowprops=dict(arrowstyle="-|>", lw=1.8, color="#0F172A"))

    # Right flow: 201 optional-treatment -> -1 missing -> External PDO Probe n = 200
    ax.annotate("", xy=(82.25, 57.5), xytext=(82.25, 64.2), arrowprops=dict(arrowstyle="-|>", lw=1.6, color="#7D4E9F"))
    ax.annotate("", xy=(82.25, 33.5), xytext=(82.25, 44.9), arrowprops=dict(arrowstyle="-|>", lw=1.8, color="#7D4E9F"))

    # Fold hygiene footer strip
    p_bot = FancyBboxPatch((1.5, 0.8), 97.0, 5.2, boxstyle="round,pad=0.3,rounding_size=0.7",
                           facecolor="#F1F5F9", edgecolor="#64748B", linewidth=1.1, zorder=2)
    ax.add_patch(p_bot)
    ax.text(50.0, 3.4,
            "Fold hygiene (primary models): prevalence filters, CLR transform, and scaling fit inside outer training folds only;\n"
            "no product key shared across cross-validation or LGO partitions.",
            ha="center", va="center", fontsize=7.0, color="#1E293B", fontweight="bold", zorder=4)

    save_exact(fig, "P5_biosample_audit_flowchart")


def main():
    meta_strict, X_strict, y_strict, _, _, _, _, all_sgbs, _ = rp.load_cfmd_cohort(
        DATA_DIR / "cFMD_v1.3.2.zip",
        data_dir=DATA_DIR,
        overrides_csv=OVERRIDES_CSV,
    )
    assert len(meta_strict) == 902
    assert int(y_strict.sum()) == 656

    make_p1(meta_strict, X_strict, y_strict)
    make_p2(meta_strict, X_strict, y_strict, all_sgbs)
    make_p4()
    make_p5()
    print(f"Rebuilt P1, P2, P4, P5 at exact {W_MM} mm (600-DPI PNG + Type-42 PDF) in {OUT_DIR}")


if __name__ == "__main__":
    main()
