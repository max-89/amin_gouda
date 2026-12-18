"""Compare published v5 results with Run A (reproduction) and Run B (shared labs merged)."""
import json, sys, pathlib
import pandas as pd, numpy as np
PUB = pathlib.Path('/home/user/amin_gouda/results_v5')
R = pathlib.Path('/tmp/claude-0/s/062788710400/scratchpad/rerun')
RUNS = {'published': PUB, 'runA_18labs': R / 'runA', 'runB_12labs': R / 'runB'}
out = []
def P(s=''): out.append(s)
def load(name, f):
    p = RUNS[name] / f
    return p if p.exists() else None

P('## 1. Cohort')
for n, d in RUNS.items():
    j = load(n, 'phase1_v3_results.json')
    if j:
        j = json.load(open(j))
        P(f"- {n}: N={j['n_strict']} raw={j['n_raw']} past={j['n_past']} products={j['n_products']} studies={j['n_studies']} lab_groups={j['n_lab_groups']} mixed_labs={j['n_mixed_labs']} SGBs={j['n_sgbs_total']}")

P('\n## 2. Key AUROCs (within-study / pooled)')
models = ['Gauge_Metadata', 'Bio_CLR_LogReg', 'Combined_Stack_CLR_Meta', 'Bio_PA_LogReg', 'Bio_RF', 'Bio_HGB', 'Bio_XGB', 'Bio_LGBM', 'Ctrl_StarterMasked_CLR', 'Sens_Bio_CLR_TestCentered', 'Combined_EqualLogit_CLR_Meta', 'Combined_StackMixedOnly_CLR_Meta', 'Combined_CLR_Concat_Meta', 'Gauge_Technical']
sums = {}
for n in RUNS:
    p = load(n, 'phase1_v3_summary.csv')
    if p is not None:
        sums[n] = pd.read_csv(p).set_index(['tier', 'model'])
if sums:
    tiers = sorted({t for s in sums.values() for t, _ in s.index})
    rows = []
    for t in tiers:
        for m in models:
            r = {'tier': t, 'model': m}
            ok = False
            for n, s in sums.items():
                if (t, m) in s.index:
                    v = s.loc[(t, m)]
                    r[f'{n}_ws'] = v['within_study_auroc']; r[f'{n}_pool'] = v['auroc']; ok = True
            if ok: rows.append(r)
    df = pd.DataFrame(rows)
    key = df['model'].isin(['Gauge_Metadata', 'Bio_CLR_LogReg', 'Combined_Stack_CLR_Meta']) | df['tier'].eq('Tier2B_LGO')
    P(df[key].round(4).to_markdown(index=False))
    df.round(6).to_csv(R / 'compare_all_auroc.csv', index=False)
    if 'runA_18labs' in sums:
        both = df.dropna(subset=['published_ws', 'runA_18labs_ws'])
        dd = (both['published_ws'] - both['runA_18labs_ws']).abs()
        P(f"\nReproduction (runA vs published), within-study AUROC over {len(both)} tier x model rows: max |diff| = {dd.max():.4f}; rows with |diff| > 0.001: {(dd > 0.001).sum()}")
        P(both.loc[dd > 0.001, ['tier', 'model', 'published_ws', 'runA_18labs_ws']].round(4).to_markdown(index=False))

P('\n## 3. Holm confirmatory contrasts')
for n in RUNS:
    p = load(n, 'phase1_v3_deltas.csv')
    if p is None: continue
    d = pd.read_csv(p)
    d = d[d['is_primary_confirmatory'].astype(str).str.lower().eq('true')]
    P(f"\n### {n}")
    P(d[['tier', 'combined_model', 'delta_metric', 'auroc_b', 'auroc_a', 'delta_auroc', 'ci_low', 'ci_high', 'p_boot', 'p_holm_primary']].round(4).to_markdown(index=False))

P('\n## 4. Random-effects meta-analysis, permutation nulls, stack weights')
for n in RUNS:
    j = load(n, 'phase1_v3_results.json')
    if not j: continue
    j = json.load(open(j))
    P(f"\n### {n}")
    for k, v in j.get('re_meta_analysis', {}).items():
        I2 = v.get('I2', v.get('i2', np.nan))
        P(f"- {k}: k={v.get('k_studies')} re_est={v.get('re_est'):+.4f} HKSJ CI [{v.get('ci_hksj_low'):+.4f}, {v.get('ci_hksj_high'):+.4f}] p_hksj={v.get('p_hksj'):.4f} p_wald={v.get('p_wald'):.4f} I2={I2}")
        if k == 'RE_LGO_MixedLabs':
            P('  - studies/deltas/weights: ' + '; '.join(f"{s.split('_Lab_')[-1]} {dl:+.3f} ({w:.1f}%)" for s, dl, w in zip(v['studies'], v['study_deltas'], v['re_weights_pct'])))
    ps = j.get('permutation_summary', {})
    for k in ['Bio_CLR_within_study_auroc_obs_matched_fixedC', 'Bio_CLR_within_study_auroc_null_mean', 'Bio_CLR_within_study_auroc_p_perm_matched', 'Bio_CLR_pooled_auroc_obs_matched_fixedC', 'Bio_CLR_pooled_auroc_null_mean', 'Gauge_Metadata_within_study_auroc_obs_matched_fixedC', 'Gauge_Metadata_within_study_auroc_null_mean']:
        if k in ps: P(f"- {k}: {ps[k]:.4f}")
    w = j.get('stack_weights_lgo', [])
    if w:
        wm = [x.get('w_meta', x.get('meta', np.nan)) if isinstance(x, dict) else (x[0] if isinstance(x, (list, tuple)) else np.nan) for x in w]
        wm = np.array([float(x) for x in wm if x is not None])
        P(f"- stack recipe weights > 0 in {(wm > 0).sum()} of {len(wm)} LGO folds; min {np.nanmin(wm):.3f}")

P('\n## 5. Optional-heat-treatment probe (raw calls among pasteurized-declared, leave-lab-out)')
for n in RUNS:
    p = load(n, 'phase1_facoltative_v3.csv')
    if p is None: continue
    f = pd.read_csv(p)
    P(f"\n### {n}")
    P(f.groupby(['provenance', 'milk_processing', 'conformal_decision_90_CLR']).size().unstack(fill_value=0).to_markdown())

P('\n## 6. Top SGBs')
for n in RUNS:
    p = load(n, 'phase1_top_sgbs_v3.csv')
    if p is None: continue
    t = pd.read_csv(p).sort_values('exact_linear_shap', ascending=False).head(15)
    P(f"\n### {n}")
    P(t[['species', 'exact_linear_shap', 'lgo_coef_mean', 'lgo_coef_std', 'is_kit_contaminant_risk']].round(3).to_markdown(index=False))

P('\n## 7. Recipe-matched (Side A) permutation results')
for n, sub in [('published', PUB), ('runA_18labs', R / 'sideA_A'), ('runB_12labs', R / 'sideA_B')]:
    p = sub / 'side_a_v5_summary.json'
    if p.exists():
        P(f"\n### {n}\n```\n{json.dumps(json.load(open(p)), indent=1)[:3000]}\n```")

text = '\n'.join(out)
(R / 'compare_report.md').write_text(text)
print(text[:20000])
