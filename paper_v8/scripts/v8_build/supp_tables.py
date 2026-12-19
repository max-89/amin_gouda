# -*- coding: utf-8 -*-
import json, pandas as pd, numpy as np
V8 = "/tmp/claude-0/s/062788710400/scratchpad/v8"
RF = f"{V8}/resF"
def fmt_p(p, k): return f"{p:.4f}"
def s3a():
    j = json.load(open(f"{RF}/side_a_v5_summary.json")); c = j["cond_perm"]
    rows = [("Within-study AUROC (6,811 pairs, 10 studies)", c["within_study"]), ("Inside matched cells (14 cells, 2,901 pairs)", c["within_cell_all"]),
            ("Inside complete-metadata matched cells (8 cells, 929 pairs)", c["within_cell_complete"]), ("Pooled AUROC", c["pooled"])]
    out = ["| Readout | Observed AUROC | Recipe-matched null (mean ± SD) | *p*-value (`(k+1)/1001`) |", "|---|---:|---:|---:|"]
    for lab, r in rows:
        sig = r["p"] < 0.05
        obs = f"**{r['obs']:.4f}**" if sig else f"{r['obs']:.4f}"
        p = f"**{r['p']:.4f}** ({r['k_ge']}/1,000 ≥ obs)" if sig else f"{r['p']:.4f} ({r['k_ge']:,}/1,000 ≥ obs)"
        out.append(f"| {lab} | {obs} | {r['null_mean']:.4f} ± {r['null_sd']:.4f} | {p} |")
    return "\n".join(out)
def s3b():
    c = pd.read_csv(f"{RF}/a_cells_pair_counts_v5.csv"); c = c[c.n_pairs > 0].sort_values("n_pairs", ascending=False)
    T = {"Uncooked": "Uncooked", "Semicooked": "Semicooked", "Cooked_curd": "Cooked", "Pasta_filata": "Pasta filata", "__MISSING__": "Unreported"}
    S = {"Selected": "Selected", "NWC": "NWC", "__MISSING__": "Unreported"}
    out = ["| Cell (`study × technology × starter`) | Complete metadata | Raw samples (units) | Past. samples (units) | Pairs | CLR AUROC |", "|---|---|---:|---:|---:|---:|"]
    for _, r in c.iterrows():
        out.append(f"| `{r.dataset_name} × {T[r.technology]} × {S[r.starter]}` | {'Yes' if r.complete else 'No'} | {r.n_raw} ({r.n_raw_prod}) | {r.n_past} ({r.n_past_prod}) | {r.n_pairs:,} | {r.clr_auroc:.3f} |")
    tot = dict(pairs=int(c.n_pairs.sum()), prodpairs=int((c.n_raw_prod * c.n_past_prod).sum()), units=int(c.n_raw_prod.sum() + c.n_past_prod.sum()))
    return "\n".join(out), tot
def s3c():
    t = pd.read_csv(f"{RF}/a_taxa_within_cell_v5.csv"); top = pd.read_csv(f"{RF}/phase1_top_sgbs_v3.csv").set_index("species")
    t = t.sort_values("diff_pairweighted_all", ascending=False)
    out = ["| Taxon | Product-pair-weighted diff. (raw − past.) | Cells (raw > past. / past. > raw) | Units present | Matches current mixed-study direction |", "|---|---:|---|---:|---|"]
    n_match = n_rev = 0
    order = list(t[t.units_present > 0].species) + list(t[t.units_present == 0].species)
    for sp in order:
        r = t[t.species == sp].iloc[0]
        md = top.loc[sp, "mixed_6study_mean_prod_prev_raw"] - top.loc[sp, "mixed_6study_mean_prod_prev_past"]
        d = r.diff_pairweighted_all
        if r.units_present == 0: m = f"Absent (mixed {md:+.3f})"
        elif abs(d) < 5e-4: m = f"No net difference in cells (mixed {md:+.3f})"
        elif np.sign(d) == np.sign(md): m = "Yes"; n_match += 1
        else: m = f"No (mixed {md:+.3f})"; n_rev += 1
        ds = "0.000" if abs(d) < 5e-4 else f"{d:+.3f}".replace("-", "−")
        out.append(f"| *{sp.replace('_', ' ')}* | {ds} | {int(r.cells_raw_gt_past)} / {int(r.cells_past_gt_raw)} | {int(r.units_present)} | {m.replace('-', '−') if m.startswith('No') or m.startswith('Absent') else m} |")
    return "\n".join(out), n_match, n_rev
NOTES = {"Lactobacillus_delbrueckii": "Masked starter", "Lacticaseibacillus_paracasei": "Top NSLAB SHAP", "Leuconostoc_mesenteroides": "Adjunct / vat taxon",
         "Lactococcus_cremoris": "Masked starter", "Limosilactobacillus_fermentum": "Exploratory NSLAB", "Brevibacterium_aurantiacum": "Smear taxon",
         "Corynebacterium_casei": "Smear taxon", "Glutamicibacter_arilaitensis": "Smear taxon", "Lactococcus_laudensis": "Psychrotrophic LAB",
         "Streptococcus_raffinosi": "Rare; described from human milk (Nguyen et al., 2024); 9 profiles from one study",
         "Psychrobacter_immobilis": "Psychrotroph", "Lactobacillus_helveticus": "Masked starter"}
GUILD = {"Starters": "Starters", "NSLAB": "NSLAB", "Rind_Smear_Halotolerant": "Rind/smear", "Other": "Ungrouped", "Psychrotrophs_Enterobacterales": "Psychrotrophs", "Staphylococci": "Staphylococci"}
def s4(cell_faecalis):
    top = pd.read_csv(f"{RF}/phase1_top_sgbs_v3.csv").sort_values("exact_linear_shap", ascending=False).head(12)
    out = ["| Species (MetaPhlAn 4 SGB) | Guild | Mean LGO *β* ± SD | SHAP | Raw prev. (%) | Past. prev. (%) | Mixed direction (raw>past / past>raw) | Note |", "|---|---|---:|---:|---:|---:|---|---|"]
    for _, r in top.iterrows():
        sp = r.species; note = NOTES.get(sp, "")
        if sp == "Enterococcus_faecalis": note = f"Strongest in-cell shift ({cell_faecalis:+.3f})"
        if sp == "Thermus_thermophilus": note = "48 past. vs. 19 raw detections; 42 of the 48 from the Teagasc group (32 at ≤ 0.3% in `BertuzziAS_2018`; 10 from the pink-discoloration study, Quigley et al., 2016); 17 of the 19 raw from UNINA"
        rg, pg = int(r.mixed_studies_raw_gt_past), int(r.mixed_studies_past_gt_raw)
        mixed = f"**{rg}/10 / {pg}/10**" if pg == 0 and rg >= 4 else f"{rg}/10 / {pg}/10"
        b = f"{r.lgo_coef_mean:+.3f}".replace("-", "−")
        out.append(f"| *{sp.replace('_', ' ')}* | {GUILD.get(r.guild, r.guild)} | {b} ± {r.lgo_coef_std:.3f} | {r.exact_linear_shap:.3f} | {r.mixed_6study_mean_prod_prev_raw*100:.1f} | {r.mixed_6study_mean_prod_prev_past*100:.1f} | {mixed} | {note} |")
    return "\n".join(out)
def s5():
    d = pd.read_csv(f"{RF}/phase1_v3_deltas.csv")
    def r(tier, model, metric=None):
        x = d[(d.tier == tier) & (d.combined_model == model)]
        if metric: x = x[x.delta_metric == metric]
        return x.iloc[0]
    spec = [("5-fold CV, GardonH_2025", "*", "Single study", "Tier1A_Mixed_GardonH_2025", "Combined_Stack_CLR_Meta", None, "Learned stack"),
            ("4-fold CV, FalardeauJ_2023", "", "Single study", "Tier1A_Mixed_FalardeauJ_2023", "Combined_Stack_CLR_Meta", None, "Learned stack"),
            ("Selected non-cooked LGO", "", "Within-study", "Tier2A_SelectedNonCooked_LeaveLabOut", "Combined_EqualLogit_CLR_Meta", "within_study", "Equal-weight"),
            ("Complete metadata LGO", "", "Within-study", "Tier2A_CompleteMetadata_LeaveLabOut", "Combined_Stack_CLR_Meta", "within_study", "Learned stack"),
            ("12-lab LGO", "", "Within-study", "Tier2B_LeaveLabGroupOut_WithinStudy6Mixed", "Combined_StackMixedOnly_CLR_Meta", "within_study", "Mixed-only stack"),
            ("22-study LOSO", "", "Within-study", "Tier2B_LOSO20_WithinStudy6Mixed", "Combined_Stack_CLR_Meta", "within_study", "Learned stack"),
            ("No opt. thermization LGO", "", "Within-study", "Tier2B_NoThermFac_WithinStudy", "Combined_Stack_CLR_Meta", "within_study", "Learned stack"),
            ("5-fold CV, UNINA_SM_2025", "", "Single study", "Tier1A_Mixed_UNINA_SM_2025", "Combined_Stack_PA_Meta", None, "P/A stack"),
            ("5-fold CV, DeFilippisF_xxxx", "", "Single study", "Tier1A_Mixed_DeFilippisF_xxxx", "Combined_Stack_PA_Meta", None, "P/A stack"),
            ("5-fold CV, WolfeBE_2014", "", "Single study", "Tier1A_Mixed_WolfeBE_2014", "Combined_Stack_PA_Meta", None, "P/A stack"),
            ("12-lab LGO", "", "Within-study", "Tier2B_LeaveLabGroupOut_WithinStudy6Mixed", "Combined_Stack_PA_Meta", "within_study", "P/A stack"),
            ("UNINA → other labs", "*", "Within-study", "Tier1B_UNINA_to_NonUNINA_WithinStudy", "Combined_Stack_PA_Meta", "within_study", "P/A stack"),
            ("Other labs → UNINA", "", "Within-study", "Tier1B_NonUNINA_to_UNINA_WithinStudy", "Combined_Stack_PA_Meta", "within_study", "P/A stack"),
            ("22-study LOSO", "", "Within-study", "Tier2B_LOSO20_WithinStudy6Mixed", "Combined_Stack_PA_Meta", "within_study", "P/A stack")]
    sgm = lambda v: ("+" if v >= 0 else "−") + f"{abs(v):.4f}"
    out = ["| Contrast (*n* \\| product keys) | Scope | Baseline (recipe) | Comparator | ΔAUROC [95% CI] | *p*<sub>boot</sub> |", "|---|---|---:|---:|---|---:|"]
    for lab, star, scope, tier, model, metric, cname in spec:
        x = r(tier, model, metric)
        out.append(f"| {lab} ({int(x.n)} \\| {int(x.n_products)}){star} | {scope} | {x.auroc_b:.4f} | {cname} {x.auroc_a:.4f} | {sgm(x.delta_auroc)} [{sgm(x.ci_low)}, {sgm(x.ci_high)}] | {x.p_boot:.4f} |")
    s = pd.read_csv(f"{RF}/phase1_v3_summary.csv")
    stack_snc = float(s[(s.tier == "Tier2A_SelectedNonCooked_LeaveLabOut") & (s.model == "Combined_Stack_CLR_Meta")].within_study_auroc.iloc[0])
    return "\n".join(out), stack_snc
def s6():
    c = pd.read_csv(f"{RF}/phase1_conformal_v3.csv"); c = c[(c.alpha == 0.10) & (c.split == "LabShift_UNINA_to_NonUNINA_All")]
    out = ["| Split (*n* cal raw/past.; *n* test) | Model | Overall cov. | Raw cov. | Past. cov. | Mean set size | No call (%) | Empty (%) | Single-call acc. (%) |", "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for m, name in [("Bio_CLR_LogReg", "CLR logistic reg."), ("Combined_Stack_CLR_Meta", "Learned stacking")]:
        r = c[c.model == m].iloc[0]
        out.append(f"| Lab shift: UNINA → others, all ({r.n_cal_raw:.1f}/{r.n_cal_past:.1f}; {int(r.n_test)}) | {name} | {r.cov_overall:.3f} | {r.cov_raw:.3f} | {r.cov_past:.3f} | {r.mean_set_size:.2f} | {r.abstain_rate*100:.1f} | {r.empty_rate*100:.1f} | {r.singleton_acc*100:.1f} |")
    return "\n".join(out)
if __name__ == "__main__":
    print(s3a()); b, tot = s3b(); print(b, tot); c, nm, nr = s3c(); print(c, nm, nr); print(s4(0.5929)); t, snc = s5(); print(t, snc); print(s6())
