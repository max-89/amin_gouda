"""Check that every typed number in main Tables 1-3 matches the results exports,
and that the LaTeX tables carry the same numbers as the Markdown tables.
Read-only. Prints one line per row; exit code 1 on any mismatch."""
import re
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

ROOT = Path(r"H:\Amin_gouda\PAPER_v7_REWRITE")
RES = Path(r"H:\Amin_gouda\results_v5")
MD = (ROOT / "MANUSCRIPT_IJFM_v7.md").read_text(encoding="utf-8")
TEX = (ROOT / "IJFM_SUBMISSION_LATEX" / "manuscript_ijfm_cas_sc.tex").read_text(encoding="utf-8")
NUM = re.compile(r"[−-]?\d[\d,]*\.?\d*")


def md_table(caption_start):
    i = MD.index(caption_start)
    rows = []
    for ln in MD[i:].splitlines()[1:]:
        if ln.startswith("|"):
            if not ln.startswith("|---"):
                rows.append([c.strip().replace("¦", "|") for c in ln.replace("\\|", "¦").strip("|").split("|")])
        elif rows:
            break
    return rows[1:]  # drop header


def f(s):
    s = re.sub(r"[*`]", "", s).replace("−", "-").replace(",", "")
    m = re.search(r"-?\d+\.?\d*", s)
    return float(m.group(0)) if m else None


fails = 0
d = pd.read_csv(RES / "phase1_v3_deltas.csv")
c = pd.read_csv(RES / "phase1_conformal_v3.csv")
t1 = pd.read_csv(ROOT / "tables" / "T1_strict_22study_cohort.csv")
print("CONFIG Table 1: 22 rows | Table 2: 14 rows | Table 3: 10 rows | plus TeX-vs-MD number parity for 3 tables")

# Table 1: per-study counts vs T1 export
for r in md_table("**Table 1.**"):
    study = r[0].replace("\\", "")
    if study.startswith("**Total"):
        continue
    row = t1[t1.Study == study]
    ok = len(row) == 1 and [int(f(r[2])), int(f(r[3])), int(f(r[4])), int(f(r[5]))] == \
        [int(row.Raw_Samples.iloc[0]), int(row.Past_Samples.iloc[0]), int(row.N_Samples.iloc[0]), int(row.N_Product_Keys.iloc[0])]
    fails += not ok
    print(f"UNIT T1 {study:22s} {'OK' if ok else 'MISMATCH'}")

# Table 2: (baseline, comparator, delta, CI, p_boot[, p_holm]) must exist as one learned-stacking row
st = d[d.combined_model == "Combined_Stack_CLR_Meta"]
for r in md_table("**Table 2.**"):
    base, comp, delta = f(r[2]), f(r[3]), f(r[4])
    ci = [float(x.replace("−", "-")) for x in re.findall(r"[−+-]\d\.\d+", r[4].split("[")[1])]
    pb = f(r[5])
    m = st[(st.auroc_b.round(4) == base) & (st.auroc_a.round(4) == comp) & (st.delta_auroc.round(4) == delta)
           & (st.ci_low.round(4) == ci[0]) & (st.ci_high.round(4) == ci[1]) & (st.p_boot.round(4) == pb)]
    ok = len(m) >= 1
    if ok and "Confirmatory" in r[0]:
        ok = any(round(float(x), 4) == f(r[6]) for x in m.p_holm_primary.dropna())
    fails += not ok
    print(f"UNIT T2 {re.sub(r'[*_]', '', r[0])[:48]:48s} {'OK' if ok else 'MISMATCH'} matches={len(m)}")

# Table 3: conformal tuple at alpha = 0.10
c10 = c[c.alpha == 0.10]
for r in md_table("**Table 3.**"):
    nums = [float(x) for x in re.findall(r"\d+\.?\d*", r[0].replace(",", ""))]
    vals = [f(x) for x in r[2:9]]
    m = c10[(c10.n_cal_raw.round(1) == nums[-3]) & (c10.n_cal_past.round(1) == nums[-2]) & (c10.n_test == nums[-1])
            & (c10.cov_overall.round(3) == vals[0]) & (c10.cov_raw.round(3) == vals[1]) & (c10.cov_past.round(3) == vals[2])
            & (c10.mean_set_size.round(2) == vals[3]) & ((c10.abstain_rate * 100).round(1) == vals[4])
            & ((c10.empty_rate * 100).round(1) == vals[5]) & ((c10.singleton_acc * 100).round(1) == vals[6])]
    ok = len(m) == 1
    fails += not ok
    print(f"UNIT T3 {r[0][:40]:40s} {r[1]:18s} {'OK' if ok else 'MISMATCH'}")

# TeX tables carry the same numbers as the Markdown tables
for cap, lab in [("**Table 1.**", "tab:cohort"), ("**Table 2.**", "tab:benchmarks"), ("**Table 3.**", "tab:conformal")]:
    rows = [r[:-1] if lab == "tab:cohort" else r for r in md_table(cap)]  # Table 1 last column = citations (\citet in TeX)
    md_nums = Counter(x.replace("−", "-").replace(",", "") for r in rows for cell in r for x in NUM.findall(re.sub(r"\(|\)", " ", cell)) if re.search(r"\d", x))
    blk = TEX[TEX.index(r"\label{" + lab + "}"):]
    blk = blk[blk.index(r"\midrule"):blk.index(r"\bottomrule")]
    blk = re.sub(r"\\citet\{[^}]*\}|\\[a-zA-Z]+", " ", blk).replace("$-$", "-")
    tex_nums = Counter(x.replace(",", "") for x in NUM.findall(re.sub(r"\(|\)", " ", blk)) if re.search(r"\d", x))
    diff_md, diff_tex = md_nums - tex_nums, tex_nums - md_nums
    ok = not diff_md and not diff_tex
    fails += not ok
    print(f"UNIT TEX {lab:15s} {'OK' if ok else 'MISMATCH'} md_only={dict(list(diff_md.items())[:6])} tex_only={dict(list(diff_tex.items())[:6])}")

print(f"VERDICT {'PASS' if fails == 0 else 'FAIL'} mismatches={fails}")
sys.exit(1 if fails else 0)
