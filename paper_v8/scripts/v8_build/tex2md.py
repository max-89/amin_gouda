import re, json
CM = json.load(open("/tmp/claude-0/s/062788710400/scratchpad/v8/text/citemap.json", encoding="utf-8"))
SEC = {}   # label -> number, filled by build_labels
FIG = {}; TAB = {}; EQ = {}
def build_labels(tex):
    # numbering of sections/subsections, figures, tables, equations in order of appearance
    sec = [0, 0]; f = t = e = 0
    for line in tex.splitlines():
        m = re.match(r"\\section\{.*?\}\\label\{(.+?)\}", line)
        if m: sec = [sec[0] + 1, 0]; SEC[m.group(1)] = f"{sec[0]}"; continue
        m = re.match(r"\\subsection\{.*?\}\\label\{(.+?)\}", line)
        if m: sec[1] += 1; SEC[m.group(1)] = f"{sec[0]}.{sec[1]}"; continue
        for lab in re.findall(r"\\label\{(fig:[^}]+)\}", line): f += 1; FIG[lab] = f
        for lab in re.findall(r"\\label\{(tab:[^}]+)\}", line): t += 1; TAB[lab] = t
        for lab in re.findall(r"\\label\{(eq:[^}]+)\}", line): e += 1; EQ[lab] = e
def cite_list(keys):
    return [CM[k.strip()] for k in keys.split(",")]
def conv_cite(m):
    cmd, opt1, opt2, keys = m.group(1), m.group(2), m.group(3), m.group(4)
    items = cite_list(keys)
    if cmd == "citet":
        out = []
        for it in items:
            a, y = it.rsplit(", ", 1); out.append(f"{a} ({y})")
        return " and ".join(out) if len(out) == 2 else ", ".join(out)
    body = "; ".join(items)
    if opt2 is not None:   # \citep[pre][post]{}
        pre = opt1 or ""
        body = (pre + " " if pre and not pre.endswith(" ") else pre) + body
    if cmd == "citealp": return body
    return f"({body})"
MATH = [
    (r"$p_{\text{boot}}", "*p*<sub>boot</sub>"), (r"$p_{\text{holm}}", "*p*<sub>holm</sub>"), (r"$p_{\text{perm}}", "*p*<sub>perm</sub>"),
    (r"$p_{\text{HKSJ}}", "*p*<sub>HKSJ</sub>"),
]
def math_inline(s):
    rep = {
        r"$w_{\mathrm{meta}}$": "*w*<sub>meta</sub>", r"$w_{\mathrm{CLR}}$": "*w*<sub>CLR</sub>",
        r"$I^2$": "*I*<sup>2</sup>", r"$\ge$": "≥", r"$\le$": "≤", r"$\pm$": "±", r"$-$": "−",
        r"$\times$": "×", r"$>$": ">", r"$<$": "<", r"$> 0$": "> 0", r"$\infty$": "∞", r"$\rightarrow$": "→",
        r"$3 \times 10^{5}$": "3 × 10^5^", r"$<10^{8}$": "<10^8^",
        r"$L_2$": "*L*<sub>2</sub>", r"$\{0.01, 0.05, 0.2, 1.0\}$": "{0.01, 0.05, 0.2, 1.0}", r"$\epsilon = 10^{-4}$": "*ε* = 10<sup>−4</sup>",
        r"$B_{\mathrm{eff}}$": "*B*<sub>eff</sub>", r"$\Delta$AUROC": "ΔAUROC", r"$\tau^2$": "*τ*<sup>2</sup>",
    }
    for k, v in rep.items(): s = s.replace(k, v)
    return s
def tex2md(s):
    s = re.sub(r"\\(citep|citet|citealp)(?:\[([^\]]*)\])?(?:\[([^\]]*)\])?\{([^}]+)\}", conv_cite, s)
    s = re.sub(r"Table~\\ref\{(tab:[^}]+)\}", lambda m: f"Table {TAB[m.group(1)]}", s)
    s = re.sub(r"Fig\.~\\ref\{(fig:[^}]+)\}", lambda m: f"Fig. {FIG[m.group(1)]}", s)
    s = re.sub(r"Section~\\ref\{(sec:[^}]+)\}", lambda m: f"Section {SEC[m.group(1)]}", s)
    s = re.sub(r"Eq\.~\(\\ref\{(eq:[^}]+)\}\)", lambda m: f"Eq. {EQ[m.group(1)]}", s)
    s = math_inline(s)
    s = re.sub(r"\\textbf\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}", r"**\1**", s)
    s = re.sub(r"\\textit\{([^{}]*)\}", r"*\1*", s)
    s = re.sub(r"\\textsuperscript\{([^}]*)\}", r"<sup>\1</sup>", s)
    s = re.sub(r"\$[^$]*\$", lambda m: m.group(0).replace("\\%", "@@PCT@@"), s)
    s = s.replace("\\textdegree{}C", "°C").replace("\\S{}", "§").replace("\\_", "_").replace("\\%", "%").replace("\\&", "&")
    s = s.replace("---", "—").replace("--", "–").replace("~", " ").replace("``", '"').replace("''", '"')
    s = s.replace("\\,", " ").replace("\\ ", " ")
    s = s.replace("@@PCT@@", "\\%")
    return s
