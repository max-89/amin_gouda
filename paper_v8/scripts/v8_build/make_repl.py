import json
R = []
def both(old_t, new_t, old_m, new_m, ct=1, cm=1):
    R.append(dict(file="tex", old=old_t, new=new_t, count=ct)); R.append(dict(file="md", old=old_m, new=new_m, count=cm))
both(r"\caption{Strict cFMD v1.3.2 cohort ($N = 902$) after BioSample provenance audit and exclusions.}",
     r"\caption{Strict cFMD v1.3.2 cohort ($N = 896$) after BioSample provenance audit, exclusions, and record corrections.}",
     "**Table 1.** Strict cFMD v1.3.2 cohort (*N* = 902) after BioSample provenance audit and exclusions.",
     "**Table 1.** Strict cFMD v1.3.2 cohort (*N* = 896) after BioSample provenance audit, exclusions, and record corrections.")
both(r"--- = study is its own laboratory group. \citet{Walsh2020}",
     r"--- = study is its own laboratory group; UNINA includes MASTER\_WP4\_TEAGASC\_1 (shared MASTER protocol), and Teagasc, Parma, and Dutton each pool studies from one laboratory (Section~\ref{sec:met_cohort}). \citet{Walsh2020}",
     "— = study is its own laboratory group. Walsh et al. (2020)",
     "— = study is its own laboratory group; UNINA includes MASTER_WP4_TEAGASC_1 (shared MASTER protocol), and Teagasc, Parma, and Dutton each pool studies from one laboratory (Section 2.1). Walsh et al. (2020)")
both(r"non-sequencing benchmarks ($N = 902$).", r"non-sequencing benchmarks ($N = 896$).",
     "non-sequencing benchmarks (<em>N</em> = 902).", "non-sequencing benchmarks (<em>N</em> = 896).")
both(r"the seven held-out mixed laboratories, and random-effects summaries (HKSJ 95\% CI and $p$) across 7 mixed laboratories and 10 mixed studies.",
     r"the six held-out mixed laboratories (Teagasc and Dutton pool their studies), and random-effects summaries (HKSJ 95\% CI and $p$) across 6 mixed laboratories and 10 mixed studies.",
     "the seven held-out mixed laboratories, and random-effects summaries (HKSJ 95% CI and <em>p</em>) across 7 mixed laboratories and 10 mixed studies.",
     "the six held-out mixed laboratories (Teagasc and Dutton pool their studies), and random-effects summaries (HKSJ 95% CI and <em>p</em>) across 6 mixed laboratories and 10 mixed studies.")
both(r"CIs and $p$-values for 3-key labs (SantAnnaMF\_2025, SaakC\_2023) are descriptive only.",
     r"CIs and $p$-values for the 3-key SantAnnaMF\_2025 are descriptive only. $^{\dagger}$Teagasc within-study AUROC comes from WalshAM\_2020, its only mixed study.",
     "CIs and *p*-values for 3-key labs (SantAnnaMF_2025, SaakC_2023) are descriptive only.",
     "CIs and *p*-values for the 3-key SantAnnaMF_2025 are descriptive only. <sup>†</sup>Teagasc within-study AUROC comes from WalshAM_2020, its only mixed study.")
both("heterogeneity under 18-group LGO.", "heterogeneity under 12-group LGO.", "heterogeneity under 18-group LGO.", "heterogeneity under 12-group LGO.")
both("learned stacking (asterisks: unreported starter culture).", "learned stacking (asterisks: unreported starter culture; Teagasc within-study pairs come from WalshAM\\_2020).",
     "learned stacking (asterisks: unreported starter culture).", "learned stacking (asterisks: unreported starter culture; Teagasc within-study pairs come from WalshAM_2020).")
both("uses all 529 non-UNINA targets", "uses all 515 non-UNINA targets", "uses all 529 non-UNINA targets", "uses all 515 non-UNINA targets")
both("per guild across 586 SGBs", "per guild across 585 SGBs", "per guild across 586 SGBs", "per guild across 585 SGBs")
# Conformal equation (5) overran the right margin in the cas-sc PDF: split it over two aligned lines (tex only).
EQ_OLD = r"\hat{q}_y = \mathrm{Quantile}_{\mathrm{higher}}\!\left(\{s_i : y_i = y\}_{\mathrm{cal}};\; \frac{\lceil (n_y + 1)(1 - \alpha) \rceil}{n_y}\right), \qquad C(x) = \{\mathrm{Raw\ if\ } 1 - \hat{p} \le \hat{q}_1,\;\; \mathrm{Pasteurized\ if\ } \hat{p} \le \hat{q}_0\}"
EQ_NEW = ("\\begin{aligned}\n"
          r"\hat{q}_y &= \mathrm{Quantile}_{\mathrm{higher}}\!\left(\{s_i : y_i = y\}_{\mathrm{cal}};\; \frac{\lceil (n_y + 1)(1 - \alpha) \rceil}{n_y}\right),\\" "\n"
          r"C(x) &= \{\mathrm{Raw\ if\ } 1 - \hat{p} \le \hat{q}_1,\;\; \mathrm{Pasteurized\ if\ } \hat{p} \le \hat{q}_0\}" "\n"
          "\\end{aligned}")
R.append(dict(file="tex", old=EQ_OLD, new=EQ_NEW, count=1))
json.dump(R, open("/tmp/claude-0/s/062788710400/scratchpad/v8/text/repl.json", "w"), ensure_ascii=False, indent=1)
print(len(R), "replacements")
