#!/usr/bin/env python3
"""Fig. 7: community structure of CLR profiles (PCA before/after per-study centering; factor R^2).
Rebuilt for paper v8. Env: RES_DIR, FIG_DIR, COHORT_TAG."""
import os, json
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Ellipse
from sklearn.decomposition import PCA

RES_DIR = Path(os.environ["RES_DIR"]); FIG_DIR = Path(os.environ["FIG_DIR"]); TAG = os.environ["COHORT_TAG"]
COH = Path(os.environ.get("COHORT_DIR", "cohort"))
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
                     "font.size": 8.0, "pdf.fonttype": 42, "ps.fonttype": 42, "axes.edgecolor": "#475569",
                     "axes.spines.top": False, "axes.spines.right": False, "axes.labelcolor": "#1E293B",
                     "xtick.color": "#334155", "ytick.color": "#334155", "legend.edgecolor": "#CBD5E1"})
W_IN = 190.0 / 25.4
RAW, PAST = "#B83A2D", "#25668F"
LAB_COL = ["#1D6FA5", "#D96B27", "#8C564B", "#7D4E9F", "#1B7A68", "#C49A0E", "#17A2B8", "#C0392B", "#D6336C", "#2E7D32", "#6D4C41"]
LAB_NICE = {"UNINA": "UNINA", "TEAGASC": "Teagasc", "PARMA": "Parma", "DUTTON": "Dutton"}
LABEL_POS = {"UNINA": (13.0, 10.5), "PARMA": (12.0, -9.0), "TEAGASC": (-1.5, 6.5), "FalardeauJ_2023": (-12.5, 10.0),
             "GardonH_2025": (-21.0, 3.0), "DUTTON": (-15.0, -7.5), "SantAnnaMF_2025": (-2.0, -11.0)} if TAG != "A" else {}
def short(l):  # in-plot labels match the legend: group names for merged labs, exact study codes otherwise
    return LAB_NICE.get(l, l)


def r2(sc, g):
    df = pd.DataFrame({"s": sc, "g": np.asarray(g)}); mu = df.s.mean(); tot = ((df.s - mu) ** 2).sum()
    return df.groupby("g").s.apply(lambda v: len(v) * (v.mean() - mu) ** 2).sum() / tot

z = np.load(COH / f"X_{TAG}.npz", allow_pickle=True); X = z["Xs"].astype(float)
m = pd.read_csv(COH / f"meta_strict_{TAG}.csv", low_memory=False)
m["raw"] = (m.pasteurization == "No").astype(int)
keep = (X > 0).sum(0) >= 2
L = np.log(X[:, keep] + 1e-4); C = L - L.mean(1, keepdims=True)
rich = (X > 0).sum(1)
p1 = PCA(n_components=10, svd_solver="full", random_state=42).fit(C); sc1 = p1.transform(C); ve1 = p1.explained_variance_ratio_
Cc = C.copy()
for d, idx in m.groupby("dataset_name").indices.items(): Cc[idx] -= Cc[idx].mean(0)
p2 = PCA(n_components=10, svd_solver="full", random_state=42).fit(Cc); sc2 = p2.transform(Cc); ve2 = p2.explained_variance_ratio_
mixed = (m.groupby("dataset_name").raw.transform("nunique") == 2).to_numpy()
res = json.loads((RES_DIR / "phase1_v3_results.json").read_text())
summ = pd.read_csv(RES_DIR / "phase1_v3_summary.csv")
cent_ws = float(summ[(summ.tier == "Tier2B_LeaveLabGroupOut_WithinStudy6Mixed") & (summ.model == "Sens_Bio_CLR_TestCentered")].within_study_auroc.iloc[0])

fig = plt.figure(figsize=(W_IN, 188.0 / 25.4))
axA = fig.add_axes([0.085, 0.555, 0.40, 0.36]); axB = fig.add_axes([0.575, 0.555, 0.40, 0.36])
axC = fig.add_axes([0.085, 0.075, 0.33, 0.27]); axD = fig.add_axes([0.545, 0.075, 0.37, 0.27]); cax = fig.add_axes([0.93, 0.075, 0.012, 0.27])
for ax in (axA, axB, axC): ax.grid(color="#CBD5E1", ls=":", lw=0.6); ax.set_axisbelow(True)

# Panel A
labs = m.lab_group.value_counts()
named = [l for l in labs.index if labs[l] >= 30]
cmap = {l: LAB_COL[i % len(LAB_COL)] for i, l in enumerate(named)}
other = [l for l in labs.index if l not in named]
for l in list(named) + ["__other__"]:
    sel = m.lab_group.isin(other).to_numpy() if l == "__other__" else (m.lab_group == l).to_numpy()
    col = "#94A3B8" if l == "__other__" else cmap[l]
    for r, mk in ((1, "o"), (0, "^")):
        s = sel & (m.raw.to_numpy() == r)
        axA.scatter(sc1[s, 0], sc1[s, 1], s=11 if mk == "o" else 13, marker=mk, color=col, alpha=0.72, edgecolors="white", linewidths=0.25)
for l in named:
    s = (m.lab_group == l).to_numpy(); cx, cy = LABEL_POS.get(l, (np.median(sc1[s, 0]), np.median(sc1[s, 1])))
    axA.text(cx, cy, short(l), color=cmap[l], fontsize=7.2, fontweight="bold",
             ha="center", va="center", bbox=dict(boxstyle="round,pad=0.18", fc="white", ec=cmap[l], lw=0.6, alpha=0.9))
axA.axhline(0, color="#64748B", ls="--", lw=0.6); axA.axvline(0, color="#64748B", ls="--", lw=0.6)
axA.set_xlabel(f"PC1 ({ve1[0]*100:.1f}% variance)"); axA.set_ylabel(f"PC2 ({ve1[1]*100:.1f}% variance)")
rp1 = np.corrcoef(sc1[:, 0], rich)[0, 1]
axA.text(0.02, 1.03, f"Before study centering (Aitchison CLR)\nLab R\u00b2: PC1 = {r2(sc1[:,0], m.lab_group)*100:.1f}%, PC2 = {r2(sc1[:,1], m.lab_group)*100:.1f}%  |  r(PC1, richness) = {rp1:+.2f}",
         transform=axA.transAxes, fontsize=7.0, va="bottom", bbox=dict(fc="#F8FAFC", ec="#CBD5E1", lw=0.6))
hA = [Line2D([], [], marker="o", ls="", color="#334155", ms=4, label=f"Raw (n = {int(m.raw.sum())})"),
      Line2D([], [], marker="^", ls="", color="#334155", ms=4, label=f"Past. (n = {int((1-m.raw).sum())})")]
hA += [Patch(color=cmap[l], label=f"{LAB_NICE.get(l, l)} (n = {labs[l]})") for l in named]
hA += [Patch(color="#94A3B8", label=f"Other {len(other)} labs (n = {int(labs[other].sum())})")]
axA.legend(handles=hA, loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=3, fontsize=6.6, frameon=True, handlelength=1.2, columnspacing=0.8)
axA.text(-0.16, 1.17, "A", transform=axA.transAxes, fontsize=10.5, fontweight="bold")

# Panel B
single = ~mixed
axB.scatter(sc2[single, 0], sc2[single, 1], s=10, color="#CBD5E1", alpha=0.6, edgecolors="none")
for r, col, mk in ((1, RAW, "o"), (0, PAST, "^")):
    s = mixed & (m.raw.to_numpy() == r)
    axB.scatter(sc2[s, 0], sc2[s, 1], s=11, marker=mk, color=col, alpha=0.65, edgecolors="white", linewidths=0.25)
    mu = sc2[s, :2].mean(0); sd = sc2[s, :2].std(0)
    axB.add_patch(Ellipse(mu, 2 * sd[0], 2 * sd[1], fill=False, ec=col, lw=1.6, ls="-" if r == 1 else "--"))
    axB.scatter(*mu, marker="D", s=46, color=col, edgecolors="white", linewidths=0.8, zorder=5)
axB.axhline(0, color="#64748B", ls="--", lw=0.6); axB.axvline(0, color="#64748B", ls="--", lw=0.6)
axB.set_xlabel(f"PC1 ({ve2[0]*100:.1f}% variance)"); axB.set_ylabel(f"PC2 ({ve2[1]*100:.1f}% variance)")
milk = [r2(sc2[mixed, i], m.pasteurization[mixed]) * 100 for i in range(3)]
rp2 = np.corrcoef(sc2[:, 0], rich)[0, 1]
axB.text(0.02, 1.03, f"After study centering: Lab R\u00b2 = {r2(sc2[:,0], m.lab_group)*100:.1f}%  |  r(PC1, rich.) = {rp2:+.2f}\n"
         f"Unsup. milk R\u00b2 (PC1/2/3): {milk[0]:.1f}%/{milk[1]:.1f}%/{milk[2]:.1f}%  |  Sup. LGO: {cent_ws:.4f}",
         transform=axB.transAxes, fontsize=7.0, va="bottom", bbox=dict(fc="#F8FAFC", ec="#CBD5E1", lw=0.6))
hB = [Line2D([], [], marker="o", ls="", color=RAW, ms=4, label="Mixed-study raw"), Line2D([], [], marker="^", ls="", color=PAST, ms=4, label="Mixed-study past."),
      Line2D([], [], marker="o", ls="", color="#CBD5E1", ms=4, label=f"Single-class (n = {int(single.sum())})"),
      Line2D([], [], color=RAW, lw=1.6, label="1-SD ellipse / diamond mean")]
axB.legend(handles=hB, loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2, fontsize=6.8, frameon=True)
axB.text(-0.16, 1.17, "B", transform=axB.transAxes, fontsize=10.5, fontweight="bold")

# Panel C
x = np.arange(10); w = 0.38
axC.bar(x - w/2, ve1 * 100, w, color="#1D6FA5", label="Before centering")
axC.bar(x + w/2, ve2 * 100, w, color="#2E8B74", label="After study centering")
axC.set_xticks(x); axC.set_xticklabels([f"PC{i+1}" for i in x], rotation=45, fontsize=7.0)
axC.set_ylabel("Variance explained (%)"); axC.set_xlabel("Principal component"); axC.legend(fontsize=7.0, frameon=True)
axC.text(-0.2, 1.06, "C", transform=axC.transAxes, fontsize=10.5, fontweight="bold")

# Panel D
rows = [("Lab group", [r2(sc1[:, i], m.lab_group) for i in range(10)]), ("Curd tech.", [r2(sc1[:, i], m.technology_of_production) for i in range(10)]),
        ("Starter", [r2(sc1[:, i], m.starter_culture) for i in range(10)]), ("Richness (r\u00b2)", [np.corrcoef(sc1[:, i], rich)[0, 1] ** 2 for i in range(10)]),
        ("Milk status", [r2(sc1[:, i], m.pasteurization) for i in range(10)])]
M = np.array([r[1] for r in rows]) * 100
hm = LinearSegmentedColormap.from_list("b", ["#F8FAFC", "#A9CCE3", "#2471A3", "#0B3C5D"])
im = axD.imshow(M, cmap=hm, vmin=0, vmax=max(55, M.max()), aspect="auto")
for i in range(M.shape[0]):
    for j in range(M.shape[1]):
        v = M[i, j]; axD.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=7.0,
                              color="white" if v >= 30 else "#1E293B", fontweight="bold" if v >= 15 else "normal")
axD.set_yticks(range(len(rows))); axD.set_yticklabels([r[0] for r in rows], fontsize=7.2)
axD.set_xticks(range(10)); axD.set_xticklabels([f"PC{i+1}" for i in range(10)], rotation=45, fontsize=7.0)
axD.set_xlabel("Principal component (before centering)")
for sp in axD.spines.values(): sp.set_visible(False)
cb = fig.colorbar(im, cax=cax); cb.set_label("Factor R\u00b2 (%)", fontsize=7.2); cb.ax.tick_params(labelsize=7.0)
axD.text(-0.27, 1.06, "D", transform=axD.transAxes, fontsize=10.5, fontweight="bold")
FIG_DIR.mkdir(parents=True, exist_ok=True)
fig.savefig(FIG_DIR / "F7_community_map_and_variance.png", dpi=600, facecolor="white")
fig.savefig(FIG_DIR / "F7_community_map_and_variance.pdf", facecolor="white")
print("F7 saved; PC1 var %.1f, lab R2 PC1 %.1f, milk mixed-centered %s, rich r PC1 %+.2f / %+.2f" % (ve1[0]*100, r2(sc1[:,0], m.lab_group)*100, np.round(milk,1), rp1, rp2))
