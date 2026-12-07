#!/usr/bin/env python3
"""Programmatic verification of IJFM_SUBMISSION_LATEX (since local pdflatex is absent)."""

from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

from docx import Document
import pymupdf


ROOT = Path(r"H:\Amin_gouda\PAPER_v7_REWRITE")
PKG = ROOT / "IJFM_SUBMISSION_LATEX"
DECL_SRC = Path(r"C:\Users\M.Amin\Downloads\declarationStatement (1).docx")


def check_balanced_braces(tex: str) -> list[str]:
    errs = []
    depth = 0
    i = 0
    line_no = 1
    while i < len(tex):
        c = tex[i]
        if c == "\n":
            line_no += 1
        if c == "\\" and i + 1 < len(tex) and tex[i + 1] in "{}%&$#_":
            i += 2
            continue
        if c == "%":
            # skip comment to end of line
            while i < len(tex) and tex[i] != "\n":
                i += 1
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth < 0:
                errs.append(f"Negative brace depth at line {line_no}")
                depth = 0
        i += 1
    if depth != 0:
        errs.append(f"Final unclosed brace depth = {depth}")
    return errs


def check_environments(tex: str) -> list[str]:
    errs = []
    stack: list[str] = []
    for m in re.finditer(r"\\(begin|end)\{([a-zA-Z0-9\*]+)\}", tex):
        kind, env = m.group(1), m.group(2)
        if kind == "begin":
            stack.append(env)
        else:
            if not stack:
                errs.append(f"Unexpected \\end{{{env}}}")
            elif stack[-1] != env:
                errs.append(f"Mismatched environment: expected \\end{{{stack[-1]}}}, got \\end{{{env}}}")
                stack.pop()
            else:
                stack.pop()
    if stack:
        errs.append(f"Unclosed environments: {stack}")
    return errs


def check_text_escapes(tex: str) -> list[str]:
    """Check for unescaped _, %, & in text mode, leftover markdown/HTML, and Unicode symbols."""
    errs = []

    # Remove comments line by line
    no_comments = []
    for ln in tex.splitlines():
        out_c = []
        j = 0
        while j < len(ln):
            if ln[j] == "\\" and j + 1 < len(ln):
                out_c.append(ln[j:j+2])
                j += 2
                continue
            if ln[j] == "%":
                break
            out_c.append(ln[j])
            j += 1
        no_comments.append("".join(out_c))
    clean = "\n".join(no_comments)

    # Check leftover markdown / HTML / unresolved placeholders / broken math escapes
    for bad in [r"**", "###", "<div", "<img", "<sub>", "<sup>", "</div>", "@@MATH", "ZZMATH", "ZZURL", "ZZCODE", r"$\_", "\\textit{$\\"]:
        if bad in clean:
            errs.append(f"Leftover Markdown/HTML/placeholder artifact: {bad!r}")
    if re.search(r"(?<!`)`(?!`)", clean):
        errs.append("Leftover unpaired markdown backtick '`'")

    # Check forbidden Unicode math/Greek/arrow/degree symbols
    forbidden_chars = "±≤≥×−∞αβΔτε°→↔"
    found_u = [c for c in forbidden_chars if c in clean]
    if found_u:
        errs.append(f"Unescaped Unicode symbols in .tex: {found_u}")
    # Also check ANY non-ASCII character in .tex
    non_ascii = sorted(set((c, hex(ord(c))) for c in clean if ord(c) > 127))
    if non_ascii:
        errs.append(f"Non-ASCII chars in .tex: {non_ascii}")

    # Check unescaped % (after removing comments, NO bare % should remain anywhere)
    for m in re.finditer(r"(?<!\\)%", clean):
        pos = m.start()
        errs.append(f"Unescaped % near: {clean[max(0,pos-25):pos+25]!r}")

    # Strip environments where _ and & are legal: equation, align, tabular*
    text_only = clean
    for env in ["equation", "align", "tabular\\*"]:
        text_only = re.sub(rf"\\begin\{{{env}\}}.*?\\end\{{{env}\}}", " ", text_only, flags=re.S)
    # Strip inline math $...$
    text_only = re.sub(r"(?<!\\)\$[^$\n]+\$", " ", text_only)
    # Strip commands whose args legitimately contain _
    text_only = re.sub(r"\\(?:label|ref|eqref|includegraphics(?:\[[^\]]*\])?|url)\{[^}]*\}", " ", text_only)

    for m in re.finditer(r"(?<!\\)_", text_only):
        pos = m.start()
        errs.append(f"Unescaped _ in text mode near: {text_only[max(0,pos-25):pos+25]!r}")
    for m in re.finditer(r"(?<!\\)&", text_only):
        pos = m.start()
        errs.append(f"Unescaped & outside table/align near: {text_only[max(0,pos-25):pos+25]!r}")

    # Check unresolved narrative citations (e.g. Author (2023) left raw)
    for m in re.finditer(r"\b[A-Z][A-Za-z\-]+(?:\s+et\s+al\.)?\s*\((?:19|20)\d{2}\)", text_only):
        errs.append(f"Possible unconverted narrative citation: {m.group(0)!r}")

    return errs


def main() -> None:
    tex_path = PKG / "manuscript_ijfm_cas_sc.tex"
    bib_path = PKG / "references.bib"
    tex = tex_path.read_text(encoding="utf-8")
    bib = bib_path.read_text(encoding="utf-8")

    failures: list[str] = []

    # 1. Braces & environments
    failures.extend(check_balanced_braces(tex))
    failures.extend(check_environments(tex))

    # 2 & 3. Escapes, markdown, Unicode, BibTeX pure ASCII
    failures.extend(check_text_escapes(tex))
    bib_non_ascii = [c for c in bib if ord(c) > 127]
    if bib_non_ascii:
        failures.append(f"Non-ASCII chars in references.bib: {sorted(set(bib_non_ascii))}")
    if check_balanced_braces(bib):
        failures.extend(["BIB: " + e for e in check_balanced_braces(bib)])

    # 4. 83/83 1-to-1 citation parity (83 since McAuley et al., 2015 was added)
    bib_keys = set(re.findall(r"@\w+\{([^,\s]+),", bib))
    cited_keys: set[str] = set()
    for m in re.finditer(r"\\cite[a-z]*(?:\[[^\]]*\])*\{([^}]+)\}", tex):
        for k in m.group(1).split(","):
            cited_keys.add(k.strip())
    missing_in_bib = sorted(cited_keys - bib_keys)
    uncited_in_tex = sorted(bib_keys - cited_keys)
    if len(bib_keys) != 83 or missing_in_bib or uncited_in_tex:
        failures.append(
            f"Citation parity mismatch: bib={len(bib_keys)}, cited={len(cited_keys)}, "
            f"missing={missing_in_bib}, uncited={uncited_in_tex}"
        )

    # 5. Figures & labels/refs
    for m in re.finditer(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", tex):
        rel = m.group(1)
        for ext in (".pdf", ".png"):
            if not (PKG / f"{rel}{ext}").exists():
                failures.append(f"Missing figure file: {rel}{ext}")
    labels = set(re.findall(r"\\label\{([^}]+)\}", tex))
    refs = set(re.findall(r"\\(?:eq)?ref\{([^}]+)\}", tex))
    missing_refs = sorted(refs - labels)
    if missing_refs:
        failures.append(f"Unresolved \\ref labels: {missing_refs}")

    # 6. cas-sc structural rules
    for req in ["cas-sc.cls", "cas-common.sty", "cas-model2-names.bst", "thumbnails"]:
        if not (PKG / req).exists():
            failures.append(f"Missing Elsevier template asset: {req}")
    if r"\linenumbers" not in tex or r"\maketitle" not in tex:
        failures.append("Missing \\maketitle or \\linenumbers")
    elif tex.index(r"\linenumbers") < tex.index(r"\maketitle"):
        failures.append("\\linenumbers must appear AFTER \\maketitle in cas-sc.cls")
    if r"\begin{highlights}" in tex:
        failures.append("\\begin{highlights} must NOT be inside .tex (uploaded separately)")
    for pkg in ["graphicx", "amsmath", "booktabs", "hyperref", "geometry", "xcolor"]:
        if re.search(rf"\\usepackage(?:\[[^\]]*\])?\{{[^}}]*\b{pkg}\b[^}}]*\}}", tex):
            failures.append(f"Conflicting package reloaded (already in cas-sc.cls): {pkg}")
    for m in re.finditer(r"\\begin\{(table|figure)\}(\[[^\]]*\])?", tex):
        opt = m.group(2) or ""
        if "pos=" not in opt:
            failures.append(f"{m.group(1)} missing cas-sc key-value 'pos=' option: {m.group(0)}")
    if r"\vline" in tex or re.search(r"\\begin\{tabular\*?\}.*?\|[^}]*\}", tex):
        failures.append("Vertical table rule detected")

    # 7. Companion files
    hl_doc = Document(PKG / "Highlights_IJFM.docx")
    bullets = [p.text.strip() for p in hl_doc.paragraphs if p.text.strip() and p.text.strip() != "Highlights"]
    if len(bullets) != 5 or any(len(b) > 85 for b in bullets):
        failures.append(f"Highlights_IJFM.docx check failed: count={len(bullets)}, lens={[len(b) for b in bullets]}")

    h_src = hashlib.sha256(DECL_SRC.read_bytes()).hexdigest()
    h_dst = hashlib.sha256((PKG / "Declaration_of_Competing_Interests.docx").read_bytes()).hexdigest()
    if h_src != h_dst:
        failures.append("Declaration_of_Competing_Interests.docx SHA-256 mismatch")

    supp_doc = pymupdf.open(PKG / "Supplementary_Material_IJFM.pdf")
    if len(supp_doc) < 1:
        failures.append("Supplementary_Material_IJFM.pdf has 0 pages")

    print("=== IJFM LaTeX Package Verification ===")
    print(f"BibTeX entries: {len(bib_keys)} | Cited keys: {len(cited_keys)} | Missing: {len(missing_in_bib)} | Uncited: {len(uncited_in_tex)}")
    print(f"Labels: {len(labels)} | Refs: {len(refs)} | Unresolved refs: {len(missing_refs)}")
    print(f"Highlights bullets: {len(bullets)} (max {max(len(b) for b in bullets)}/85 chars)")
    print(f"Declaration SHA-256 match: {h_src == h_dst}")
    print(f"Supplementary PDF pages: {len(supp_doc)}")

    if failures:
        print("\nFAILURES:")
        for f in failures:
            print(" -", f)
        sys.exit(1)
    print("\nVERDICT: ALL CHECKS PASSED (0 failures)")


if __name__ == "__main__":
    main()
