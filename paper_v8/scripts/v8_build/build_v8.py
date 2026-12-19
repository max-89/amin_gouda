# -*- coding: utf-8 -*-
"""Assemble paper v8 tex + md from v7.3 using the new paragraphs, tables and captions."""
import re, sys, json, difflib
sys.path.insert(0, "/tmp/claude-0/s/062788710400/scratchpad/v8/text")
import tex2md as T
from v8_paras import ABSTRACT, P
from tables_v8 import table1, table2, table3
FILL = json.load(open("/tmp/claude-0/s/062788710400/scratchpad/v8/text/fill.json", encoding="utf-8"))
SRC_T = "/home/user/amin_gouda/paper_v7.3/IJFM_SUBMISSION_LATEX/manuscript_ijfm_cas_sc.tex"
SRC_M = "/home/user/amin_gouda/paper_v7.3/MANUSCRIPT_IJFM_v7.3.md"
DST_T = "/home/user/amin_gouda/paper_v8/IJFM_SUBMISSION_LATEX/manuscript_ijfm_cas_sc.tex"
DST_M = "/home/user/amin_gouda/paper_v8/MANUSCRIPT_IJFM_v8.md"
tex = open(SRC_T, encoding="utf-8").read(); md = open(SRC_M, encoding="utf-8").read()
T.build_labels(tex)
def fill(s):
    for k, v in FILL.items(): s = s.replace("{" + k + "}", v)
    left = [k for k in ["ABS_GROUPING", "SENS_PARA", "DISC_STACK_1", "LIM_5", "CONCLUSIONS"] if "{" + k + "}" in s]
    assert not left, left
    return s
log = []
tl = tex.split("\n"); ml = md.split("\n")
def md_index_for(old_tex_line):
    conv = T.tex2md(old_tex_line.replace(r"\item ", ""))
    cands = [(difflib.SequenceMatcher(None, l[:300], conv[:300]).ratio(), i) for i, l in enumerate(ml) if len(l) > 150]
    r, i = max(cands)
    return i, r
# ---- abstract
ia = tl.index(r"\begin{abstract}") + 1
old_ab = tl[ia]; new_ab = fill(ABSTRACT); tl[ia] = new_ab
j, r = md_index_for(old_ab); assert r > 0.8, r
ml[j] = T.tex2md(new_ab); log.append(("abstract", r))
# ---- paragraphs
for anchor, new in P:
    hits = [i for i, l in enumerate(tl) if l.startswith(anchor)]
    assert len(hits) == 1, (anchor, len(hits))
    i = hits[0]; old = tl[i]; newf = fill(new)
    j, r = md_index_for(old); assert r > 0.75, (anchor, r)
    tl[i] = newf
    md_new = T.tex2md(newf)
    if newf.startswith(r"\item "):
        # md list item: keep the md numbering prefix
        prefix = re.match(r"^(\d+\.\s+)", ml[j]).group(1) if re.match(r"^\d+\.\s+", ml[j]) else ""
        md_new = prefix + T.tex2md(newf[len(r"\item "):])
    ml[j] = md_new; log.append((anchor[:40], round(r, 3)))
tex = "\n".join(tl); md = "\n".join(ml)
# ---- tables
t1t, t1m = table1(tex, md)
s = tex.index(r"\midrule", tex.index(r"\label{tab:cohort}")) + len(r"\midrule") + 1
e = tex.index(r"\bottomrule", s)
tex = tex[:s] + "\n".join(t1t) + "\n" + tex[e:]
ms = md.index("| GardonH_2025 |"); me = md.index("| **Total** |"); me = md.index("\n", me)
md = md[:ms] + "\n".join(t1m) + md[me:]
t2t, t2m = table2()
s = tex.index(r"\midrule", tex.index(r"\label{tab:benchmarks}")) + len(r"\midrule") + 1; e = tex.index(r"\bottomrule", s)
tex = tex[:s] + "\n".join(t2t) + "\n" + tex[e:]
ms = md.index("| **Confirmatory 1:**"); me = md.index("\n\n", ms)
md = md[:ms] + "\n".join(t2m) + md[me:]
t3t, t3m = table3()
s = tex.index(r"\midrule", tex.index(r"\label{tab:conformal}")) + len(r"\midrule") + 1; e = tex.index(r"\bottomrule", s)
tex = tex[:s] + "\n".join(t3t) + "\n" + tex[e:]
ms = md.index("| Within UNINA (72.2/10.2; 89) | CLR"); me = md.index("\n\n", ms)
md = md[:ms] + "\n".join(t3m) + md[me:]
# ---- small replacements (tex, md) with expected counts
REPL = json.load(open("/tmp/claude-0/s/062788710400/scratchpad/v8/text/repl.json", encoding="utf-8"))
for item in REPL:
    target = item["file"]; old, new, cnt = item["old"], fill(item["new"]), item.get("count", 1)
    src = tex if target == "tex" else md
    n = src.count(old); assert n == cnt, (target, old[:70], n)
    src = src.replace(old, new)
    if target == "tex": tex = src
    else: md = src
open(DST_T, "w", encoding="utf-8").write(tex); open(DST_M, "w", encoding="utf-8").write(md)
for l in log: print(l)
print("written", len(tex), len(md))
