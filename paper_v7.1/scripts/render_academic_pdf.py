#!/usr/bin/env python3
"""Render Elsevier-style academic PDF from MANUSCRIPT_IJFM_DRAFT.md using Chrome headless."""

import argparse
import base64
import html
import pathlib
import re
import subprocess
import tempfile
import markdown


CHROME_CANDIDATES = [
    pathlib.Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    pathlib.Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
]

LATEX_MAP = {
    r"\Delta": "&Delta;",
    r"\alpha": "&alpha;",
    r"\beta": "&beta;",
    r"\tau": "&tau;",
    r"\sigma": "&sigma;",
    r"\eta": "&eta;",
    r"\epsilon": "&epsilon;",
    r"\emptyset": "&empty;",
    r"\lceil": "&lceil;",
    r"\rceil": "&rceil;",
    r"\ge": "&ge;",
    r"\le": "&le;",
    r"\approx": "&approx;",
    r"\times": "&times;",
    r"\in": "&isin;",
    r"\neq": "&ne;",
    r"\pm": "&plusmn;",
    r"\cdot": "&middot;",
    r"\rightarrow": "&rarr;",
    r"\leftrightarrow": "&harr;",
    r"\sum": "&sum;",
    r"\ln": '<span class="rm">ln</span>',
    r"\exp": '<span class="rm">exp</span>',
    r"\min": '<span class="rm">min</span>',
    r"\ell": "&#8467;",
    r"\;": " ",
    r"\,": " ",
    r"\qquad": "&nbsp;&nbsp;&nbsp;&nbsp;",
    r"\quad": "&nbsp;&nbsp;",
    r"\_": "_",
    r"\%": "%",
}


def find_browser() -> pathlib.Path:
    for p in CHROME_CANDIDATES:
        if p.exists():
            return p
    raise FileNotFoundError("Chrome/Edge executable not found.")


def _extract_braced(s: str, pos: int) -> tuple[str, int]:
    """Extract content of balanced {...} starting at pos where s[pos] == '{'."""
    depth = 0
    start = pos + 1
    i = pos
    while i < len(s):
        if s[i] == "{":
            depth += 1
        elif s[i] == "}":
            depth -= 1
            if depth == 0:
                return s[start:i], i + 1
        i += 1
    return s[start:], len(s)


def _replace_frac_balanced(s: str) -> str:
    while r"\frac{" in s:
        idx = s.find(r"\frac{")
        num, p1 = _extract_braced(s, idx + 5)
        if p1 < len(s) and s[p1] == "{":
            den, p2 = _extract_braced(s, p1)
            rep = f'<span class="frac"><span class="num">{num}</span><span class="den">{den}</span></span>'
            s = s[:idx] + rep + s[p2:]
        else:
            break
    return s


def latex_inline_to_html(expr: str) -> str:
    s = expr.strip()
    # Escaped underscores first inside \text or math
    s = s.replace(r"\_", "_")
    s = s.replace("{,}", ",")
    # Handle \text{...} and \mathrm{...}
    s = re.sub(r"\\(?:text|mathrm)\{([^}]*)\}", lambda m: f'<span class="rm">{html.escape(m.group(1))}</span>', s)
    # Handle \mathcal{...}
    s = re.sub(r"\\mathcal\{([^}]*)\}", lambda m: f"<i>{html.escape(m.group(1))}</i>", s)
    # Handle \hat{x}, \tilde{x}, and \bar{x}
    s = re.sub(r"\\hat\{([^}]*)\}", r"\1&#770;", s)
    s = re.sub(r"\\tilde\{([^}]*)\}", r"\1&#771;", s)
    s = re.sub(r"\\bar\{([^}]*)\}", r"\1&#772;", s)
    # Balanced \frac{...}{...}
    s = _replace_frac_balanced(s)
    # Remove sizing wrappers \left / \right and spacing \!
    s = s.replace(r"\left(", "(").replace(r"\right)", ")").replace(r"\left\{", "{").replace(r"\right\}", "}")
    s = s.replace(r"\!", "")
    # Replace symbols (longest keys first)
    for k in sorted(LATEX_MAP.keys(), key=len, reverse=True):
        s = s.replace(k, LATEX_MAP[k])
    # Subscripts and superscripts _{...} / ^{...} and single-char _x / ^x
    for _ in range(2):
        s = re.sub(r"_\{([^{}]*)\}", r"<sub>\1</sub>", s)
        s = re.sub(r"\^\{([^{}]*)\}", r"<sup>\1</sup>", s)
    s = re.sub(r"_([A-Za-z0-9])", r"<sub>\1</sub>", s)
    s = re.sub(r"\^([A-Za-z0-9\*])", r"<sup>\1</sup>", s)
    s = s.replace(r"\{", "{").replace(r"\}", "}")
    return f'<span class="math">{s}</span>'


def convert_inline_formatting(md_text: str) -> str:
    # Protect display equations $$ ... $$ (catching (N) either inside at end or outside right after)
    def repl_display(m):
        eq_body = m.group(1).strip()
        eq_num = m.group(2) or ""
        if not eq_num:
            m_in = re.search(r"^(.*?)(?:\\q?quad\s*)+\((\d+)\)\s*$", eq_body, re.S)
            if m_in:
                eq_body = m_in.group(1).strip()
                eq_num = m_in.group(2)
        rendered = latex_inline_to_html(eq_body)
        num_html = f'<span class="eq-num">({html.escape(eq_num)})</span>' if eq_num else ""
        return f'\n<div class="eq-row"><div class="eq-body">{rendered}</div>{num_html}</div>\n'

    text = re.sub(r"\$\$(.*?)\$\$\s*(?:\((\d+)\))?", repl_display, md_text, flags=re.S)

    # Protect inline code spans before math replacement so $ inside backticks is untouched
    code_spans = []

    def hold_code(m):
        code_spans.append(m.group(0))
        return f"@@CODESPAN_{len(code_spans)-1}@@"

    text = re.sub(r"`[^`]+`", hold_code, text)

    # Replace inline $...$
    def repl_inline(m):
        return latex_inline_to_html(m.group(1))

    text = re.sub(r"(?<!\\)\$([^\$\n]+?)(?<!\\)\$", repl_inline, text)
    text = text.replace(r"\$", "$")

    # Superscripts ^x^ outside code (e.g. ^a,*^ or ^a^)
    text = re.sub(r"\^([^^\n]{1,12})\^", r"<sup>\1</sup>", text)

    # Restore code spans
    for i, c in enumerate(code_spans):
        text = text.replace(f"@@CODESPAN_{i}@@", c)
    return text


def embed_figures_as_data_uri(html_body: str, base_dir: pathlib.Path) -> str:
    def repl_img(m):
        prefix, src, suffix = m.group(1), m.group(2), m.group(3)
        p = pathlib.Path(src)
        if not p.is_absolute():
            p = (base_dir / p).resolve()
        if p.exists() and p.suffix.lower() in {".png", ".jpg", ".jpeg"}:
            mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
            b64 = base64.b64encode(p.read_bytes()).decode("ascii")
            return f"{prefix}data:{mime};base64,{b64}{suffix}"
        return m.group(0)

    return re.sub(r'(<img\s+[^>]*src=["\'])([^"\']+)(["\'][^>]*>)', repl_img, html_body)


def _filter_refs_for_text(refs_sec: str, scope_text: str) -> list[str]:
    """Return subset of Harvard reference bullets cited inside scope_text."""
    kept_refs = []
    for ln in refs_sec.splitlines():
        if not ln.strip().startswith("- "):
            continue
        m_ref = re.match(r"^- ([^,]+(?:, [^,]+)*),\s*(?:[A-Z]\.|[^,]+,)*.*?\b((?:19|20)\d{2})\.", ln.strip())
        keep = False
        if m_ref:
            lead = ln.strip()[2:].split(",")[0].strip()
            yr = re.search(r"\b((?:19|20)\d{2})\.", ln.strip())
            yr_s = yr.group(1) if yr else ""
            if yr_s and re.search(rf"\b{re.escape(lead)}\b[^\n]{{0,50}}\b{yr_s}\b", scope_text):
                keep = True
        if "European Food Safety Authority" in ln and "2021" in scope_text:
            keep = True
        if keep:
            kept_refs.append(ln)
    if not kept_refs:
        kept_refs = [ln for ln in refs_sec.splitlines() if ln.strip().startswith("- ")]
    return kept_refs


def slice_sections_for_mode(md_raw: str, mode: str) -> tuple[str, str]:
    """Return (sliced_markdown, scope_banner) for 'intro', 'part1', or 'full'."""
    if mode == "full":
        return md_raw, ""
    if mode not in {"intro", "part1"}:
        raise ValueError(f"Unknown mode: {mode}")

    m_header = re.search(r"^(# .*?)(?=\n## Abstract|\n## 1\. Introduction)", md_raw, re.S)
    m_kw = re.search(r"(\*\*Keywords:\*\*.*?\n)", md_raw)
    end_marker = r"(?=\n## 2\. Materials and methods)" if mode == "intro" else r"(?=\n## 3\. Results)"
    m_body = re.search(rf"(## 1\. Introduction.*?){end_marker}", md_raw, re.S)
    m_refs = re.search(r"(## References.*)\Z", md_raw, re.S)
    if not (m_header and m_body and m_refs):
        raise ValueError(f"Could not locate expected manuscript sections for {mode} mode.")

    header = m_header.group(1).strip()
    kw = m_kw.group(1).strip() if m_kw else ""
    body_slice = m_body.group(1).strip()
    refs_sec = m_refs.group(1).strip()
    kept_refs = _filter_refs_for_text(refs_sec, body_slice)

    if mode == "intro":
        banner = (
            '<div class="scope-box">'
            "<strong>Section 1 — Introduction, Literature Review, and Prior-Art Comparative Synthesis:</strong> "
            "Prepared for submission to <em>International Journal of Food Microbiology</em>, enclosing subsections "
            "1.1–1.4, Comparative Study Table 1, and all cited verified primary references."
            "</div>"
        )
    else:
        banner = (
            '<div class="scope-box">'
            "<strong>Manuscript Stage I Deliverable (Verified Pre-Result Sections):</strong> "
            "Title Page, Section 1 (Introduction, Literature Review, and Prior-Art Comparative Synthesis), "
            "Section 2 (Materials and Methods, Cohort Eligibility Audit, and Statistical/Conformal Protocol), "
            "and Cited Verified References. Sections 3–5 (Results, Discussion, Conclusions) and the Abstract "
            "will be populated directly from the final clean-cohort <code>v3</code> outputs upon completion of the active GPU run."
            "</div>"
        )
    parts = [header]
    if kw:
        parts.append(kw)
    parts.append("---\n\n" + body_slice + "\n\n---\n\n## References\n\n" + "\n".join(kept_refs))
    return "\n\n".join(parts), banner


CSS_TEMPLATE = """
@page {
  size: A4 portrait;
  margin: 18mm 16mm 18mm 16mm;
  @top-left {
    content: "International Journal of Food Microbiology — Preprint Manuscript";
    font-family: "Liberation Sans", "Segoe UI", Arial, sans-serif;
    font-size: 7.5pt;
    color: #4b5563;
    border-bottom: 0.5pt solid #cbd5e1;
    padding-bottom: 3pt;
    margin-bottom: 6pt;
  }
  @top-right {
    content: "Ibrahim and Gouda";
    font-family: "Liberation Sans", "Segoe UI", Arial, sans-serif;
    font-size: 7.5pt;
    color: #4b5563;
    border-bottom: 0.5pt solid #cbd5e1;
    padding-bottom: 3pt;
    margin-bottom: 6pt;
  }
  @bottom-left {
    content: "Confound-controlled raw-milk cheese metagenomics benchmark";
    font-family: "Liberation Sans", "Segoe UI", Arial, sans-serif;
    font-size: 7.5pt;
    color: #6b7280;
  }
  @bottom-right {
    content: "Page " counter(page) " of " counter(pages);
    font-family: "Liberation Sans", "Segoe UI", Arial, sans-serif;
    font-size: 7.5pt;
    color: #374151;
    font-weight: 600;
  }
}

@page :first {
  @top-left { content: none; border: none; }
  @top-right { content: none; border: none; }
}

* { box-sizing: border-box; }

body {
  font-family: "Georgia", "Liberation Serif", "Times New Roman", serif;
  font-size: 9.75pt;
  line-height: 1.44;
  color: #111827;
  margin: 0;
  padding: 0;
  text-align: justify;
  hyphens: auto;
}

.journal-banner {
  border-top: 3pt solid #0f3d5e;
  border-bottom: 1pt solid #94a3b8;
  padding: 6pt 0 6pt 0;
  margin-bottom: 11pt;
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  font-family: "Liberation Sans", "Segoe UI", Arial, sans-serif;
}

.journal-banner .j-name {
  font-size: 10pt;
  font-weight: 700;
  color: #0f3d5e;
  letter-spacing: 0.3pt;
}

.journal-banner .j-type {
  font-size: 8pt;
  color: #475569;
  text-transform: uppercase;
  letter-spacing: 0.6pt;
}

h1 {
  font-family: "Liberation Sans", "Segoe UI", Arial, sans-serif;
  font-size: 15.5pt;
  line-height: 1.24;
  font-weight: 700;
  color: #0f172a;
  text-align: left;
  margin: 0 0 9pt 0;
  break-after: avoid;
}

h2 {
  font-family: "Liberation Sans", "Segoe UI", Arial, sans-serif;
  font-size: 11.5pt;
  font-weight: 700;
  color: #0f3d5e;
  border-bottom: 0.8pt solid #cbd5e1;
  padding-bottom: 2.5pt;
  margin: 15pt 0 7pt 0;
  text-align: left;
  break-after: avoid;
}

h3 {
  font-family: "Liberation Sans", "Segoe UI", Arial, sans-serif;
  font-size: 10pt;
  font-weight: 700;
  color: #1e293b;
  margin: 11pt 0 4.5pt 0;
  text-align: left;
  break-after: avoid;
}

p {
  margin: 0 0 6.5pt 0;
  orphans: 3;
  widows: 3;
}

.meta-block p {
  font-family: "Liberation Sans", "Segoe UI", Arial, sans-serif;
  font-size: 8.6pt;
  line-height: 1.38;
  text-align: left;
  color: #334155;
  margin-bottom: 4pt;
}

.scope-box {
  background: #f8fafc;
  border-left: 2.5pt solid #0f3d5e;
  border-top: 0.5pt solid #cbd5e1;
  border-right: 0.5pt solid #cbd5e1;
  border-bottom: 0.5pt solid #cbd5e1;
  padding: 6.5pt 9pt;
  margin: 8pt 0 11pt 0;
  font-family: "Liberation Sans", "Segoe UI", Arial, sans-serif;
  font-size: 8.2pt;
  line-height: 1.36;
  text-align: left;
  color: #1e293b;
}

.keywords-line {
  font-family: "Liberation Sans", "Segoe UI", Arial, sans-serif;
  font-size: 8.5pt;
  color: #1e293b;
  background: #f8fafc;
  padding: 5pt 8pt;
  border: 0.5pt solid #e2e8f0;
  border-radius: 2pt;
  text-align: left;
  margin: 6pt 0 10pt 0;
}

hr {
  border: none;
  border-top: 0.6pt solid #cbd5e1;
  margin: 9pt 0;
}

code {
  font-family: "Consolas", "Liberation Mono", monospace;
  font-size: 8.2pt;
  background: #f1f5f9;
  color: #0f172a;
  padding: 0.5pt 2.5pt;
  border-radius: 2pt;
}

ul, ol {
  margin: 4pt 0 7pt 0;
  padding-left: 16pt;
}

li {
  margin-bottom: 3.5pt;
}

/* Elsevier Booktabs Tables */
.table-wrap {
  margin: 9pt 0 11pt 0;
  break-inside: avoid;
}

.table-caption {
  font-family: "Liberation Sans", "Segoe UI", Arial, sans-serif;
  font-size: 8.1pt;
  line-height: 1.3;
  color: #1e293b;
  text-align: left;
  margin-bottom: 3.5pt;
}

table {
  width: 100%;
  border-collapse: collapse;
  font-family: "Liberation Sans", "Segoe UI", Arial, sans-serif;
  font-size: 6.75pt;
  line-height: 1.24;
  text-align: left;
  border-top: 1.4pt solid #0f172a;
  border-bottom: 1.4pt solid #0f172a;
  margin: 4pt 0 6pt 0;
  break-inside: avoid;
  table-layout: auto;
}

thead th {
  font-weight: 700;
  color: #0f172a;
  background: #f1f5f9;
  border-bottom: 0.9pt solid #334155;
  padding: 3.5pt 3.5pt;
  vertical-align: bottom;
}

tbody td {
  padding: 2.8pt 3.2pt;
  border-bottom: 0.4pt solid #e2e8f0;
  vertical-align: top;
  overflow-wrap: normal;
  word-break: normal;
}

.table-wide table {
  font-size: 6.1pt;
  line-height: 1.22;
}

.table-wide thead th {
  padding: 3pt 2.5pt;
}

.table-wide tbody td {
  padding: 2.4pt 2.5pt;
}

.table-wide table code {
  font-size: 5.95pt;
}

table code {
  font-size: 6.45pt;
  padding: 0.2pt 1.5pt;
}

.table-footnote {
  font-family: "Liberation Sans", "Segoe UI", Arial, sans-serif;
  font-size: 7.4pt;
  line-height: 1.28;
  color: #334155;
  text-align: left;
  margin-top: 2pt;
}

tbody tr:last-child td {
  border-bottom: none;
}

tbody tr:nth-child(even) td {
  background: #fafafa;
}

/* Display Equations */
.eq-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin: 7pt 0;
  padding: 4pt 8pt;
  background: #f8fafc;
  border-left: 1.5pt solid #94a3b8;
  break-inside: avoid;
}

.eq-body {
  flex: 1;
  text-align: center;
  font-family: "Cambria Math", "Georgia", serif;
  font-size: 9.5pt;
}

.eq-num {
  font-family: "Liberation Sans", "Segoe UI", Arial, sans-serif;
  font-size: 8.5pt;
  color: #475569;
  margin-left: 10pt;
}

.math {
  font-family: "Cambria Math", "Georgia", serif;
}

.math .rm {
  font-family: "Georgia", serif;
  font-style: normal;
}

.frac {
  display: inline-flex;
  flex-direction: column;
  vertical-align: middle;
  text-align: center;
  font-size: 82%;
  line-height: 1.05;
  margin: 0 2pt;
}

.frac .num {
  border-bottom: 0.6pt solid #111827;
  padding: 0 2pt 1pt 2pt;
}

.frac .den {
  padding: 1pt 2pt 0 2pt;
}

/* Figures */
.fig-box {
  margin: 10pt 0 12pt 0;
  padding: 6pt;
  border: 0.5pt solid #cbd5e1;
  background: #ffffff;
  break-inside: avoid;
  text-align: center;
}

.fig-box img {
  max-width: 100%;
  height: auto;
  display: block;
  margin: 0 auto 5pt auto;
}

.fig-caption {
  font-family: "Liberation Sans", "Segoe UI", Arial, sans-serif;
  font-size: 8.1pt;
  line-height: 1.32;
  color: #1e293b;
  text-align: left;
}

/* References */
.refs-list ul {
  list-style: none;
  padding-left: 0;
  margin: 5pt 0 0 0;
}

.refs-list li {
  font-size: 8.25pt;
  line-height: 1.34;
  text-align: left;
  padding-left: 14pt;
  text-indent: -14pt;
  margin-bottom: 3.6pt;
  word-break: break-word;
}
"""


def build_html_document(md_raw: str, mode: str, base_dir: pathlib.Path) -> str:
    sliced_md, scope_banner = slice_sections_for_mode(md_raw, mode)
    # Strip markdown file:/// links around local files so PDF displays clean plain text / code names
    sliced_md = re.sub(r"\[(`[^`]+`)\]\(file:///[^)]+\)", r"\1", sliced_md)
    sliced_md = convert_inline_formatting(sliced_md)

    html_body = markdown.markdown(
        sliced_md,
        extensions=["tables", "fenced_code", "sane_lists"],
        output_format="html5",
    )

    # Style top metadata block & keywords & References container cleanly
    html_body = re.sub(
        r"(<h1[^>]*>.*?</h1>)(.*?)(<hr\s*/?>)",
        lambda m: f"{m.group(1)}<div class=\"meta-block\">{m.group(2)}</div>{scope_banner}{m.group(3)}",
        html_body,
        count=1,
        flags=re.S,
    )
    html_body = re.sub(
        r"<p><strong>Keywords:</strong>(.*?)</p>",
        r'<div class="keywords-line"><strong>Keywords:</strong>\1</div>',
        html_body,
        flags=re.S,
    )
    html_body = re.sub(
        r'(<h2[^>]*>References</h2>\s*)(<ul>.*</ul>)',
        r'\1<div class="refs-list">\2</div>',
        html_body,
        flags=re.S,
    )
    html_body = re.sub(
        r"<p>(<strong>Table (\d+)\..*?)</p>\s*(<table>.*?</table>)",
        lambda m: (
            f'<div class="table-wrap {"table-wide" if m.group(3).count("<th>") >= 9 else ""}"><div class="table-caption">{m.group(1)}</div>'
            + m.group(3).replace("_", "_<wbr>")
            + "</div>"
        ),
        html_body,
        flags=re.S,
    )

    html_body = embed_figures_as_data_uri(html_body, base_dir)

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>IJFM Manuscript</title>
<style>{CSS_TEMPLATE}</style>
</head>
<body>
<div class="journal-banner">
  <span class="j-name">International Journal of Food Microbiology</span>
  <span class="j-type">Original Research Article</span>
</div>
{html_body}
</body>
</html>
"""
    return doc


def render_pdf(md_path: pathlib.Path, out_pdf: pathlib.Path, mode: str) -> None:
    browser = find_browser()
    md_raw = md_path.read_text(encoding="utf-8")
    html_str = build_html_document(md_raw, mode=mode, base_dir=md_path.parent)

    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".html", encoding="utf-8", delete=False) as tf:
        tf.write(html_str)
        tmp_html = pathlib.Path(tf.name)

    try:
        cmd = [
            str(browser),
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--no-pdf-header-footer",
            f"--print-to-pdf={out_pdf}",
            tmp_html.as_uri(),
        ]
        cp = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if cp.returncode != 0 or not out_pdf.exists():
            raise RuntimeError(f"PDF render failed (rc={cp.returncode}): {cp.stderr}")
        print(f"Rendered PDF ({mode}): {out_pdf} ({out_pdf.stat().st_size:,} bytes)")
    finally:
        tmp_html.unlink(missing_ok=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", default=r"h:\Amin_gouda\manuscript\MANUSCRIPT_IJFM_DRAFT.md")
    ap.add_argument("--out", default=r"h:\Amin_gouda\manuscript\IJFM_Intro_LitReview_Methods_v3.pdf")
    ap.add_argument("--mode", choices=["part1", "intro", "full"], default="part1")
    args = ap.parse_args()
    render_pdf(pathlib.Path(args.md), pathlib.Path(args.out), args.mode)


if __name__ == "__main__":
    main()
