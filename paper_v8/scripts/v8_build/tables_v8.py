# -*- coding: utf-8 -*-
"""Generate Tables 1-3 (tex + md) for paper v8 from the run F outputs."""
import re, json
import pandas as pd, numpy as np
V8 = "/tmp/claude-0/s/062788710400/scratchpad/v8"
LAB = {"UNINA": "UNINA", "TEAGASC": "Teagasc", "PARMA": "Parma", "DUTTON": "Dutton"}
ORDER = ["GardonH_2025", "CM_UNINA_FFOOD", "UNINA_SM_2025", "FalardeauJ_2023", "MASTER_WP4_UNINA_1", "WalshAM_2020", "DeFilippisF_xxxx",
         "SantAnnaMF_2025", "WolfeBE_2014", "SaakC_2023", "FontanaF_2023", "MASTER_WP4_UNINA_2", "BertuzziAS_2018", "PorcellatoD_2016",
         "QuigleyL_2016", "MASTER_WP4_TEAGASC_1", "YangC_2021", "LeechJ_2020", "MilaniC_2019", "QuijadaN_2022", "EscobarZepedaA_2016", "YasirM_2023"]
TECH = {"Cooked_curd": "Cooked", "Semicooked": "Semi-cooked", "Pasta_filata": "PF", "Uncooked": "Uncooked", "__MISSING__": "Unrep."}
def tech_list(vals, fmt):
    names = sorted({TECH[v] for v in vals if v != "__MISSING__"}, key=lambda s: s.replace("PF", "Pasta filata"))
    out = [(r"\textit{Pasta filata}" if fmt == "tex" else "*Pasta filata*") if n == "PF" else n for n in names]
    if "__MISSING__" in set(vals): out.append("Unrep.")
    return ", ".join(out)
def milk_list(vals):
    return ", ".join(sorted(v.replace("_", " ") for v in set(vals)))
def source_cells(old_tex, old_md):
    st, sm = {}, {}
    for l in old_tex.splitlines():
        m = re.match(r"^([A-Za-z0-9_\\]+?) & .* & (\\cite.+?) \\\\$", l)
        if m: st[m.group(1).replace("\\_", "_")] = m.group(2)
    for l in old_md.splitlines():
        if l.startswith("| ") and l.count("|") >= 11:
            c = [x.strip() for x in l.strip("|").split("|")]
            if c[0] in ORDER: sm[c[0]] = c[-1]
    return st, sm
def table1(old_tex, old_md):
    m = pd.read_csv(f"{V8}/cohort/meta_strict_F.csv", low_memory=False); m["raw"] = (m.pasteurization == "No").astype(int)
    st, sm = source_cells(old_tex, old_md)
    tex_rows, md_rows = [], []
    for d in ORDER:
        g = m[m.dataset_name == d]; lab = g.lab_group.iloc[0]
        labd = LAB.get(lab, "---")
        keys = g.prod_key.nunique(); nn = g.loc[g.commercial_name.isna(), "prod_key"].nunique()
        opt = int(((g.thermisation == "Facoltative") & (g.raw == 1)).sum())
        vals = [d, labd, int(g.raw.sum()), int((1 - g.raw).sum()), len(g), f"{keys} ({nn})", opt, milk_list(g.milk_source)]
        tex_rows.append(" & ".join([d.replace("_", "\\_"), vals[1]] + [str(v) for v in vals[2:7]] + [vals[7], tech_list(g.technology_of_production, "tex"), st[d]]) + r" \\")
        md_rows.append("| " + " | ".join([d, "—" if labd == "---" else labd] + [str(v) for v in vals[2:7]] + [vals[7], tech_list(g.technology_of_production, "md"), sm[d]]) + " |")
    tot = (int(m.raw.sum()), int((1 - m.raw).sum()), len(m), m.prod_key.nunique(), m.loc[m.commercial_name.isna(), "prod_key"].nunique(),
           int(((m.thermisation == "Facoltative") & (m.raw == 1)).sum()), m.lab_group.nunique())
    tex_rows.append(r"\midrule")
    tex_rows.append(rf"\textbf{{Total}} & \textbf{{{tot[6]} groups}} & \textbf{{{tot[0]}}} & \textbf{{{tot[1]}}} & \textbf{{{tot[2]}}} & \textbf{{{tot[3]} ({tot[4]})}} & \textbf{{{tot[5]}}} & \textbf{{5 species + mixed}} & \textbf{{4 technologies + Unrep.}} & --- \\")
    md_rows.append(f"| **Total** | **{tot[6]} groups** | **{tot[0]}** | **{tot[1]}** | **{tot[2]}** | **{tot[3]} ({tot[4]})** | **{tot[5]}** | **5 species + mixed** | **4 technologies + Unrep.** | — |")
    return tex_rows, md_rows
# ---------------- Table 2
def table2():
    d = pd.read_csv(f"{V8}/resF/phase1_v3_deltas.csv"); d = d[d.combined_model == "Combined_Stack_CLR_Meta"]
    def row(tier, metric=None):
        x = d[d.tier == tier]
        if metric: x = x[x.delta_metric == metric]
        return x.iloc[0]
    f4 = lambda v: f"{v:.4f}"
    def sg(v): return ("+" if v >= 0 else "$-$") + f"{abs(v):.4f}"
    def sgm(v): return ("+" if v >= 0 else "−") + f"{abs(v):.4f}"
    spec = [
        ("conf", r"\textbf{Confirmatory 1:} 5-fold CV, UNINA\_SM\_2025", "**Confirmatory 1:** 5-fold CV, UNINA_SM_2025", "Tier1A_Mixed_UNINA_SM_2025", None, "Single study", ""),
        ("conf", r"\textbf{Confirmatory 2:} 5-fold CV, DeFilippisF\_xxxx", "**Confirmatory 2:** 5-fold CV, DeFilippisF_xxxx", "Tier1A_Mixed_DeFilippisF_xxxx", None, "Single study", ""),
        ("conf", r"\textbf{Confirmatory 3:} 5-fold CV, WolfeBE\_2014", "**Confirmatory 3:** 5-fold CV, WolfeBE_2014", "Tier1A_Mixed_WolfeBE_2014", None, "Single study", ""),
        ("conf", r"\textbf{Confirmatory 4:} 12-lab LGO", "**Confirmatory 4:** 12-lab LGO", "Tier2B_LeaveLabGroupOut_WithinStudy6Mixed", "within_study", "Within-study", ""),
        ("conf", r"\textbf{Confirmatory 5:} UNINA $\rightarrow$ other labs", "**Confirmatory 5:** UNINA → other labs", "Tier1B_UNINA_to_NonUNINA_WithinStudy", "within_study", "Within-study", "*"),
        ("conf", r"\textbf{Confirmatory 6:} Other labs $\rightarrow$ UNINA", "**Confirmatory 6:** Other labs → UNINA", "Tier1B_NonUNINA_to_UNINA_WithinStudy", "within_study", "Within-study", ""),
        ("expl", r"\textit{Exploratory:} 10-mixed 5-fold CV", "*Exploratory:* 10-mixed 5-fold CV", "Tier1A_All6Mixed_WithinStudy5Fold", "within_study", "Within-study", ""),
        ("lab", r"\textit{Held-out lab:} SantAnnaMF\_2025", "*Held-out lab:* SantAnnaMF_2025", "Tier2B_LeaveLabOut_Lab_SantAnnaMF_2025", None, "Lab LGO", "*"),
        ("lab", r"\textit{Held-out lab:} GardonH\_2025", "*Held-out lab:* GardonH_2025", "Tier2B_LeaveLabOut_Lab_GardonH_2025", None, "Lab LGO", "*"),
        ("lab", r"\textit{Held-out lab:} FalardeauJ\_2023", "*Held-out lab:* FalardeauJ_2023", "Tier2B_LeaveLabOut_Lab_FalardeauJ_2023", None, "Lab LGO", ""),
        ("lab", r"\textit{Held-out lab:} Dutton (WolfeBE\_2014, SaakC\_2023*)", "*Held-out lab:* Dutton (WolfeBE_2014, SaakC_2023*)", "Tier2B_LeaveLabOut_Lab_DUTTON", None, "Within-study", ""),
        ("lab", r"\textit{Held-out lab:} UNINA", "*Held-out lab:* UNINA", "Tier2B_LeaveLabOut_Lab_UNINA", None, "Within-study", ""),
        ("lab", r"\textit{Held-out lab:} Teagasc (WalshAM\_2020$^{\dagger}$)", "*Held-out lab:* Teagasc (WalshAM_2020<sup>†</sup>)", "Tier2B_LeaveLabOut_Lab_TEAGASC", None, "Within-study", ""),
    ]
    tex, md = [], []
    for kind, lt, lm, tier, metric, scope, star in spec:
        r = row(tier, metric)
        n, k = int(r.n), int(r.n_products)
        holm = r.p_holm_primary
        holm_t = "---" if pd.isna(holm) else (rf"\textbf{{{holm:.4f}}}" if holm < 0.05 else f"{holm:.4f}")
        holm_m = "—" if pd.isna(holm) else (f"**{holm:.4f}**" if holm < 0.05 else f"{holm:.4f}")
        ci_t = f"{sg(r.delta_auroc)} [{sg(r.ci_low)}, {sg(r.ci_high)}]"; ci_m = f"{sgm(r.delta_auroc)} [{sgm(r.ci_low)}, {sgm(r.ci_high)}]"
        tex.append(f"{lt} ({n} $|$ {k}){star} & {scope} & {f4(r.auroc_b)} & Learned stack {f4(r.auroc_a)} & {ci_t} & {f4(r.p_boot)} & {holm_t} \\\\")
        md.append(f"| {lm} ({n} \\| {k}){star} | {scope} | {f4(r.auroc_b)} | Learned stack {f4(r.auroc_a)} | {ci_m} | {f4(r.p_boot)} | {holm_m} |")
    return tex, md
# ---------------- Table 3
def table3():
    c = pd.read_csv(f"{V8}/resF/phase1_conformal_v3.csv"); c = c[c.alpha == 0.10]
    spec = [("Exchangeable_InUNINA_5Seed", "Bio_CLR_LogReg", "Within UNINA"), ("Exchangeable_InUNINA_5Seed", "Combined_Stack_CLR_Meta", "Within UNINA"),
            ("LabShift_UNINA_to_NonUNINA_Mixed", "Bio_CLR_LogReg", "Lab shift: UNINA RA others, mixed"), ("LabShift_UNINA_to_NonUNINA_Mixed", "Combined_Stack_CLR_Meta", "Lab shift: UNINA RA others, mixed"),
            ("LabShift_NonUNINA_to_UNINA_Mixed", "Bio_CLR_LogReg", "Lab shift: Others RA UNINA, mixed"), ("LabShift_NonUNINA_to_UNINA_Mixed", "Combined_Stack_CLR_Meta", "Lab shift: Others RA UNINA, mixed"),
            ("TechShift_Uncooked", "Bio_CLR_LogReg", "Technology shift: Uncooked held out"), ("TechShift_Semicooked", "Bio_CLR_LogReg", "Technology shift: Semi-cooked held out"),
            ("TechShift_Cooked_curd", "Bio_CLR_LogReg", "Technology shift: Cooked curd held out"), ("TechShift_Pasta_filata", "Bio_CLR_LogReg", "Technology shift: PF held out")]
    bold = {("Exchangeable_InUNINA_5Seed", "Combined_Stack_CLR_Meta"): ["cov_overall"],
            ("LabShift_UNINA_to_NonUNINA_Mixed", "Bio_CLR_LogReg"): ["cov_raw"], ("LabShift_UNINA_to_NonUNINA_Mixed", "Combined_Stack_CLR_Meta"): ["cov_raw"],
            ("LabShift_NonUNINA_to_UNINA_Mixed", "Bio_CLR_LogReg"): ["cov_past"], ("LabShift_NonUNINA_to_UNINA_Mixed", "Combined_Stack_CLR_Meta"): ["cov_past"],
            ("TechShift_Uncooked", "Bio_CLR_LogReg"): ["cov_overall"], ("TechShift_Semicooked", "Bio_CLR_LogReg"): ["cov_overall"], ("TechShift_Pasta_filata", "Bio_CLR_LogReg"): ["cov_past"]}
    tex, md = [], []
    for split, model, lab in spec:
        r = c[(c.split == split) & (c.model == model)].iloc[0]
        nt = f"{r.n_test:.1f}".rstrip("0").rstrip(".")
        head = f"({r.n_cal_raw:.1f}/{r.n_cal_past:.1f}; {nt})"
        mname = "CLR logistic reg." if model == "Bio_CLR_LogReg" else "Learned stacking"
        cells = [("cov_overall", f"{r.cov_overall:.3f}"), ("cov_raw", f"{r.cov_raw:.3f}"), ("cov_past", f"{r.cov_past:.3f}"), ("mean_set_size", f"{r.mean_set_size:.2f}"),
                 ("abstain_rate", f"{r.abstain_rate*100:.1f}"), ("empty_rate", f"{r.empty_rate*100:.1f}"), ("singleton_acc", f"{r.singleton_acc*100:.1f}")]
        bl = bold.get((split, model), [])
        ct = [rf"\textbf{{{v}}}" if k in bl else v for k, v in cells]; cm = [f"**{v}**" if k in bl else v for k, v in cells]
        lt = lab.replace("RA", r"$\rightarrow$").replace("PF", r"\textit{Pasta filata}"); lm = lab.replace("RA", "→").replace("PF", "*Pasta filata*")
        tex.append(f"{lt} {head} & {mname} & " + " & ".join(ct) + r" \\")
        md.append(f"| {lm} {head} | {mname} | " + " | ".join(cm) + " |")
    return tex, md
if __name__ == "__main__":
    t, m = table2(); print("\n".join(t)); print("\n".join(m))
    t, m = table3(); print("\n".join(t)); print("\n".join(m))
