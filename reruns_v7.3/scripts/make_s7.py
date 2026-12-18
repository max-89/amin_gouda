"""Build Supplementary Table S7: published vs rebuilt vs alternative lab groupings vs corrected data."""
import json, pathlib, pandas as pd, numpy as np
R = pathlib.Path('/tmp/claude-0/s/062788710400/scratchpad/rerun'); PUB = pathlib.Path('/home/user/amin_gouda/results_v5')
RUNS = [('Published (Colab)', PUB, PUB), ('Rebuilt, 18 groups', R/'runA', R/'sideA_A'), ('Lab map B, 12', R/'runB', R/'sideA_B'),
        ('Lab map C, 12', R/'runC', R/'sideA_C'), ('Lab map D, 11', R/'runD', R/'sideA_D'),
        ('Corrected data, 18', R/'runE', R/'sideA_E'), ('Corrected data, map C', R/'runF', R/'sideA_F')]
def f3(x): return '' if x is None or (isinstance(x, float) and np.isnan(x)) else f'{x:.3f}'
def pv(x): return '' if x is None or (isinstance(x, float) and np.isnan(x)) else (f'{x:.3f}' if x >= 0.0005 else '<0.001')
cols = {}
for name, d, sa in RUNS:
    if not (d / 'phase1_v3_results.json').exists(): continue
    j = json.load(open(d / 'phase1_v3_results.json')); s = pd.read_csv(d / 'phase1_v3_summary.csv'); dl = pd.read_csv(d / 'phase1_v3_deltas.csv')
    def ws(t, m, c='within_study_auroc'):
        r = s[(s.tier == t) & (s.model == m)]; return float(r[c].iloc[0]) if len(r) else np.nan
    def hol(t):
        r = dl[(dl.tier == t) & (dl.combined_model == 'Combined_Stack_CLR_Meta') & (dl.is_primary_confirmatory.astype(str).str.lower() == 'true')]
        return r.iloc[0] if len(r) else None
    c = {}
    c['N (raw / pasteurized)'] = f"{j['n_strict']} ({j['n_raw']} / {j['n_past']})"
    c['Laboratory groups (mixed)'] = f"{j['n_lab_groups']} ({j['n_mixed_labs']})"
    for lab, t in [('UNINA_SM_2025', 'Tier1A_Mixed_UNINA_SM_2025'), ('DeFilippisF_xxxx', 'Tier1A_Mixed_DeFilippisF_xxxx'), ('WolfeBE_2014', 'Tier1A_Mixed_WolfeBE_2014')]:
        h = hol(t)
        c[f'Tier 1A {lab}: recipe / CLR / stack'] = f"{f3(ws(t,'Gauge_Metadata'))} / {f3(ws(t,'Bio_CLR_LogReg'))} / {f3(ws(t,'Combined_Stack_CLR_Meta'))}"
        c[f'Tier 1A {lab}: stack − recipe (p_boot; Holm p)'] = f"{h.delta_auroc:+.3f} ({pv(h.p_boot)}; {pv(h.p_holm_primary)})" if h is not None else ''
    t = 'Tier2B_LeaveLabGroupOut_WithinStudy6Mixed'; h = hol(t)
    c['LGO within-study: recipe / CLR / stack'] = f"{f3(ws(t,'Gauge_Metadata'))} / {f3(ws(t,'Bio_CLR_LogReg'))} / {f3(ws(t,'Combined_Stack_CLR_Meta'))}"
    c['LGO pooled CLR'] = f3(ws(t, 'Bio_CLR_LogReg', 'auroc'))
    c['LGO stack − recipe [95% CI] (Holm p)'] = f"{h.delta_auroc:+.3f} [{h.ci_low:+.3f}, {h.ci_high:+.3f}] ({pv(h.p_holm_primary)})"
    for lab, t in [('UNINA → others', 'Tier1B_UNINA_to_NonUNINA_WithinStudy'), ('Others → UNINA', 'Tier1B_NonUNINA_to_UNINA_WithinStudy')]:
        h = hol(t)
        c[f'{lab}: recipe → stack (Holm p)'] = f"{h.auroc_b:.3f} → {h.auroc_a:.3f} ({pv(h.p_holm_primary)}); n = {int(h.n)}"
    re_ = j['re_meta_analysis']['RE_LGO_MixedLabs']
    c['Random-effects stacking gain across mixed labs [HKSJ CI] (p; I²)'] = f"k = {re_['k_studies']}: {re_['re_est']:+.3f} [{re_['ci_hksj_low']:+.3f}, {re_['ci_hksj_high']:+.3f}] ({pv(re_['p_hksj'])}; {re_['I2_pct']:.1f}%)"
    ps = j['permutation_summary']
    c['Fixed-C CLR within-study vs study-stratified null (p)'] = f"{ps['Bio_CLR_within_study_auroc_obs_matched_fixedC']:.3f} vs {ps['Bio_CLR_within_study_auroc_null_mean']:.3f} ({pv(ps['Bio_CLR_within_study_auroc_p_perm_matched'])})"
    if (sa / 'side_a_v5_summary.json').exists():
        cp = json.load(open(sa / 'side_a_v5_summary.json'))['cond_perm']; ob = json.load(open(sa / 'side_a_v5_summary.json'))['observed']
        c['Recipe-matched null: within-study (p)'] = f"{cp['within_study']['obs']:.3f} vs {cp['within_study']['null_mean']:.3f} ({pv(cp['within_study']['p'])})"
        c['Recipe-matched: matched cells (k; p)'] = f"{cp['within_cell_all']['obs']:.3f} (k = {ob['within_cell_all_k']}; {pv(cp['within_cell_all']['p'])})"
        c['Recipe-matched: complete-metadata cells (k; p)'] = f"{cp['within_cell_complete']['obs']:.3f} (k = {ob['within_cell_complete_k']}; {pv(cp['within_cell_complete']['p'])})"
    t = 'Tier2A_CompleteMetadata_LeaveLabOut'
    c['Complete-metadata LGO: CLR vs recipe'] = f"{f3(ws(t,'Bio_CLR_LogReg'))} vs {f3(ws(t,'Gauge_Metadata'))}"
    w = [x.get('w_meta') for x in j.get('stack_weights_lgo', []) if isinstance(x, dict)]
    c['Positive recipe weights (LGO folds)'] = f"{sum(1 for x in w if x and x > 0)}/{len(w)}"
    fac = pd.read_csv(d / 'phase1_facoltative_v3.csv'); p_ = fac[(fac.provenance == 'LeaveLabOut_PDO') & (fac.milk_processing == 'Pasteurized')]
    c['Probe: raw calls among pasteurized-declared'] = f"{(p_.conformal_decision_90_CLR == 'CERTIFY_RAW').sum()}/{len(p_)}"
    top = pd.read_csv(d / 'phase1_top_sgbs_v3.csv'); th = top[top.species.str.contains('Thermus_thermophilus')]
    c['Thermus thermophilus LGO coefficient (mean ± SD)'] = f"{th.lgo_coef_mean.iloc[0]:+.3f} ± {th.lgo_coef_std.iloc[0]:.3f}" if len(th) else ''
    cols[name] = c
T = pd.DataFrame(cols)
T.to_csv(R / 'S7_sensitivity.csv'); (R / 'S7_sensitivity.md').write_text(T.to_markdown())
print(T.to_markdown())
