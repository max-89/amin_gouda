#!/usr/bin/env python3
"""Fig. 6: per-study product prevalence difference (raw - past.) for the top-16 SHAP SGBs plus two raw-milk NSLAB.
Rebuilt for paper v8 from the cohort dump and pipeline outputs. Env: RES_DIR, FIG_DIR, COHORT_TAG."""
import os, sys, json
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.patches import Patch, Rectangle
sys.path.insert(0, str(Path(__file__).parent))
from prev_by_study import prevalence_table

RES_DIR = Path(os.environ["RES_DIR"]); FIG_DIR = Path(os.environ["FIG_DIR"]); TAG = os.environ["COHORT_TAG"]
COH = Path(os.environ.get("COHORT_DIR", "cohort"))
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
                     "font.size": 8.0, "pdf.fonttype": 42, "ps.fonttype": 42, "axes.edgecolor": "#475569"})
W_IN = 190.0 / 25.4
GUILD_COL = {"NSLAB": "#B83A2D", "Starters": "#D96B27", "Rind_Smear_Halotolerant": "#1B7A68",
             "Psychrotrophs_Enterobacterales": "#1D6FA5", "Other": "#64748B", "Staphylococci": "#7D4E9F"}
CMAP = LinearSegmentedColormap.from_list("div", ["#1F5F8B", "#6FA3C7", "#F5F1E4", "#DF816D", "#B83A2D"])
ABBR = {"GardonH_2025": "GardonH'25", "UNINA_SM_2025": "UNINA_SM'25", "DeFilippisF_xxxx": "DeFilippisF", "WolfeBE_2014": "WolfeBE'14",
        "WalshAM_2020": "WalshAM'20", "FalardeauJ_2023": "FalardeauJ'23", "MASTER_WP4_UNINA_1": "MASTER_UNINA_1",
        "CM_UNINA_FFOOD": "CM_FFOOD", "SantAnnaMF_2025": "SantAnnaMF'25", "SaakC_2023": "SaakC'23"}

top = pd.read_csv(RES_DIR / "phase1_top_sgbs_v3.csv").sort_values("exact_linear_shap", ascending=False).reset_index(drop=True)
cells = pd.read_csv(RES_DIR / "a_taxa_within_cell_v5.csv")
extra = ["Schleiferilactobacillus_harbinensis", "Lacticaseibacillus_rhamnosus"]
sel = top.head(16).copy()
sel = pd.concat([sel, top[top.species.isin(extra) & ~top.species.isin(sel.species)]], ignore_index=True)
sel["mean_diff"] = sel.mixed_6study_mean_prod_prev_raw - sel.mixed_6study_mean_prod_prev_past
sel["net"] = sel.mixed_studies_raw_gt_past - sel.mixed_studies_past_gt_raw
sel = sel.sort_values(["net", "mean_diff"], ascending=[False, False]).reset_index(drop=True)

z = np.load(COH / f"X_{TAG}.npz", allow_pickle=True); meta = pd.read_csv(COH / f"meta_strict_{TAG}.csv", low_memory=False)
pt = prevalence_table(meta, z["Xs"], list(z["sgbs"]), sel.species.tolist())
meta["raw"] = (meta.pasteurization == "No").astype(int)
keys = {d: (g[g.raw == 1].prod_key.nunique(), g[g.raw == 0].prod_key.nunique()) for d, g in meta.groupby("dataset_name") if g.raw.nunique() == 2}
pairs = {d: int(g.raw.sum() * (1 - g.raw).sum()) for d, g in meta.groupby("dataset_name") if g.raw.nunique() == 2}
big = sorted([d for d, k in keys.items() if min(k) >= 5], key=lambda d: -pairs[d])
small = sorted([d for d, k in keys.items() if min(k) < 5], key=lambda d: -pairs[d])
cols = big + small
n_mixed = len(cols); n_mixed_samples = int(meta.dataset_name.isin(cols).sum())

D = pt.pivot(index="species", columns="study", values="diff").reindex(index=sel.species, columns=cols)
A = pt.pivot(index="species", columns="study", values="absent").reindex(index=sel.species, columns=cols)

fig = plt.figure(figsize=(W_IN, 192.0 / 25.4))
ax = fig.add_axes([0.335, 0.235, 0.445, 0.665])
nr, nc = D.shape
norm = Normalize(-75, 75)
for i in range(nr):
    for j in range(nc):
        v = D.iloc[i, j]; ab = bool(A.iloc[i, j])
        col = "#F5F1E4" if ab else CMAP(norm(np.clip(v, -75, 75)))
        ax.add_patch(Rectangle((j, i), 1, 1, facecolor=col, edgecolor="white", lw=1.4))
        if j >= len(big):
            ax.add_patch(Rectangle((j, i), 1, 1, facecolor="none", edgecolor="white", lw=0, hatch="///", alpha=0.55))
        if ab:
            txt, fw, tc = "\u00b7", "normal", "#64748B"
        else:
            r = int(round(v)); txt = f"{r:+d}" if r != 0 else "0"
            fw = "bold" if (abs(r) >= 25 and j < len(big)) else "normal"
            tc = "white" if abs(r) >= 60 else "#1E293B"
        ax.text(j + 0.5, i + 0.5, txt, ha="center", va="center", fontsize=6.9, fontweight=fw, color=tc)
ax.axvline(len(big), color="#1E293B", lw=1.6)
ax.set_xlim(0, nc); ax.set_ylim(nr, 0)
ax.set_xticks(np.arange(nc) + 0.5)
ax.set_xticklabels([f"{ABBR.get(d, d)} ({keys[d][0]}/{keys[d][1]})" for d in cols], rotation=58, ha="right", fontsize=7.2)
ax.set_yticks(np.arange(nr) + 0.5)
starters = set(top.loc[top.is_starter_masked_ctrl.astype(bool), "species"])
ylabels = [rf"$\it{{{sp.split('_')[0]}\ {sp.split('_')[1]}}}$" + (" [starter]" if sp in starters else "") for sp in sel.species]
ax.set_yticklabels(ylabels, fontsize=7.3)
ax.tick_params(axis="y", pad=13, length=0)
for sp_ in ["top", "right", "bottom", "left"]: ax.spines[sp_].set_visible(False)
for i, g in enumerate(sel.guild):
    ax.scatter(-0.20, i + 0.5, s=30, color=GUILD_COL.get(g, "#64748B"), clip_on=False, zorder=5)
ax.text(len(big) / 2, -0.55, "\u22655 keys/class", ha="center", va="bottom", fontsize=7.6, fontweight="bold", color="#1E293B")
ax.text(len(big) + len(small) / 2, -0.55, "<5 keys in \u22651 class (hatched)", ha="center", va="bottom", fontsize=7.6, fontweight="bold", color="#334155")
# right-hand columns
x1, x2 = nc + 0.25, nc + 2.05
ax.text(x1, -0.55, "Mixed", ha="left", va="bottom", fontsize=7.6, fontweight="bold", color="#1E293B")
ax.text(x2, -0.55, "14-cell \u0394", ha="left", va="bottom", fontsize=7.6, fontweight="bold", color="#1E293B")
cellmap = cells.set_index("species")
for i, r in sel.iterrows():
    rg, pg = int(r.mixed_studies_raw_gt_past), int(r.mixed_studies_past_gt_raw)
    if pg == 0 and rg >= 4: c, fw = "#B83A2D", "bold"
    elif rg > pg: c, fw = "#1E293B", "normal"
    else: c, fw = "#25668F", "normal"
    ax.text(x1, i + 0.5, f"{rg}/{n_mixed} vs {pg}", ha="left", va="center", fontsize=7.2, color=c, fontweight=fw, clip_on=False)
    if r.species in cellmap.index:
        cr = cellmap.loc[r.species]; dv = float(cr.diff_pairweighted_all)
        if int(cr.units_present) == 0: t, c, fw = "0.000 (absent)", "#64748B", "normal"
        else:
            t = f"{dv:+.3f} ({int(cr.cells_raw_gt_past)}/{int(cr.cells_past_gt_raw)})"
            if dv >= 0.2: c, fw = "#B83A2D", "bold"
            elif dv >= 0.05: c, fw = "#B83A2D", "normal"
            elif dv >= 0: c, fw = "#475569", "normal"
            else: c, fw = "#25668F", "normal"
    else:
        t, c, fw = "\u2014", "#94A3B8", "normal"
    ax.text(x2, i + 0.5, t, ha="left", va="center", fontsize=7.2, color=c, fontweight=fw, clip_on=False)
# legend
handles = [Patch(facecolor=GUILD_COL[g], label=l) for g, l in [("NSLAB", "NSLAB"), ("Starters", "Starters"), ("Rind_Smear_Halotolerant", "Rind/smear"),
           ("Psychrotrophs_Enterobacterales", "Psychro./Enterobact."), ("Other", "Other")]]
handles.append(Patch(facecolor="#E2E8F0", edgecolor="#94A3B8", hatch="///", label="<5 keys in a class"))
fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.53, 0.995), ncol=3, frameon=True, fontsize=7.4, edgecolor="#CBD5E1")
# colorbar
cax = fig.add_axes([0.335, 0.065, 0.445, 0.018])
sm = plt.cm.ScalarMappable(cmap=CMAP, norm=norm)
cb = fig.colorbar(sm, cax=cax, orientation="horizontal", extend="both")
cb.set_label("Prevalence diff. raw \u2212 past. (percentage points) [clipped at \u00b175]", fontsize=7.4)
cb.set_ticks([-75, -50, -25, 0, 25, 50, 75]); cb.ax.tick_params(labelsize=7.2)
FIG_DIR.mkdir(parents=True, exist_ok=True)
fig.savefig(FIG_DIR / "F6_taxon_by_study_heatmap.png", dpi=600, facecolor="white")
fig.savefig(FIG_DIR / "F6_taxon_by_study_heatmap.pdf", facecolor="white")
print("F6 saved;", nr, "taxa x", nc, "studies; n =", n_mixed_samples)
