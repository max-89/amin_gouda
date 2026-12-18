import json, pathlib, pandas as pd, numpy as np
R = pathlib.Path('/tmp/claude-0/s/062788710400/scratchpad/rerun'); PUB = pathlib.Path('/home/user/amin_gouda/results_v5')
RUNS = [('Published', PUB, PUB), ('A', R/'runA', R/'sideA_A'), ('B', R/'runB', R/'sideA_B'), ('C', R/'runC', R/'sideA_C'),
        ('D', R/'runD', R/'sideA_D'), ('E', R/'runE', R/'sideA_E'), ('F', R/'runF', R/'sideA_F')]
def p3(x): return f'{x:.3f}' if x >= 0.0005 else '<0.001'
rows = {}
for name, d, sa in RUNS:
    j = json.load(open(d/'phase1_v3_results.json')); s = pd.read_csv(d/'phase1_v3_summary.csv'); dl = pd.read_csv(d/'phase1_v3_deltas.csv')
    def ws(t, m, c='within_study_auroc'): return float(s[(s.tier == t) & (s.model == m)][c].iloc[0])
    def hol(t): return dl[(dl.tier == t) & (dl.combined_model == 'Combined_Stack_CLR_Meta') & (dl.is_primary_confirmatory.astype(str).str.lower() == 'true')].iloc[0]
    c = {}
    c['N (raw / past.)'] = f"{j['n_strict']} ({j['n_raw']}/{j['n_past']})"
    c['Lab groups (mixed)'] = f"{j['n_lab_groups']} ({j['n_mixed_labs']})"
    c['UNINA_SM_2025 CLR'] = f"{ws('Tier1A_Mixed_UNINA_SM_2025','Bio_CLR_LogReg'):.3f}"
    for lab in ['UNINA_SM_2025', 'DeFilippisF_xxxx', 'WolfeBE_2014']:
        h = hol(f'Tier1A_Mixed_{lab}'); c[f'{lab}: Δ stack (Holm p)'] = f"{h.delta_auroc:+.3f} ({p3(h.p_holm_primary)})"
    t = 'Tier2B_LeaveLabGroupOut_WithinStudy6Mixed'
    c['LGO recipe / CLR / stack'] = f"{ws(t,'Gauge_Metadata'):.3f} / {ws(t,'Bio_CLR_LogReg'):.3f} / {ws(t,'Combined_Stack_CLR_Meta'):.3f}"
    h = hol(t); c['LGO: Δ stack (Holm p)'] = f"{h.delta_auroc:+.3f} ({p3(h.p_holm_primary)})"
    h = hol('Tier1B_UNINA_to_NonUNINA_WithinStudy'); c['UNINA → others (Holm p)'] = f"{h.auroc_b:.3f} → {h.auroc_a:.3f} ({p3(h.p_holm_primary)})"
    h = hol('Tier1B_NonUNINA_to_UNINA_WithinStudy'); c['Others → UNINA (Holm p)'] = f"{h.auroc_b:.3f} → {h.auroc_a:.3f} ({p3(h.p_holm_primary)})"
    re_ = j['re_meta_analysis']['RE_LGO_MixedLabs']; c['RE gain, k (HKSJ p; I²)'] = f"{re_['re_est']:+.3f}, {re_['k_studies']} ({p3(re_['p_hksj'])}; {re_['I2_pct']:.0f}%)"
    cp = json.load(open(sa/'side_a_v5_summary.json'))['cond_perm']
    c['Recipe-matched: CLR vs null (p)'] = f"{cp['within_study']['obs']:.3f} vs {cp['within_study']['null_mean']:.3f} ({p3(cp['within_study']['p'])})"
    c['14 matched cells (p)'] = f"{cp['within_cell_all']['obs']:.3f} ({p3(cp['within_cell_all']['p'])})"
    c['8 complete cells (p)'] = f"{cp['within_cell_complete']['obs']:.3f} ({p3(cp['within_cell_complete']['p'])})"
    t = 'Tier2A_CompleteMetadata_LeaveLabOut'; c['Complete-metadata LGO: CLR vs recipe'] = f"{ws(t,'Bio_CLR_LogReg'):.3f} vs {ws(t,'Gauge_Metadata'):.3f}"
    w = [x.get('w_meta') for x in j['stack_weights_lgo'] if isinstance(x, dict)]; c['Positive recipe weights'] = f"{sum(1 for x in w if x and x > 0)}/{len(w)}"
    f = pd.read_csv(d/'phase1_facoltative_v3.csv'); pp = f[(f.provenance == 'LeaveLabOut_PDO') & (f.milk_processing == 'Pasteurized')]
    c['Probe raw calls (past.-declared)'] = f"{(pp.conformal_decision_90_CLR == 'CERTIFY_RAW').sum()}/{len(pp)}"
    top = pd.read_csv(d/'phase1_top_sgbs_v3.csv'); th = top[top.species.str.contains('Thermus_thermophilus')]
    c['*Thermus* LGO coefficient'] = f"{th.lgo_coef_mean.iloc[0]:+.3f}"
    rows[name] = c
T = pd.DataFrame(rows)
T.index.name = 'Statistic'
md = T.to_markdown()
(R/'S7_compact.md').write_text(md); T.to_csv(R/'S7_compact.csv')
print(md)
