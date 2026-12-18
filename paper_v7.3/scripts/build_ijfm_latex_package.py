#!/usr/bin/env python3
"""Build complete Elsevier cas-sc.cls LaTeX submission package for IJFM from PAPER_v7_REWRITE."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import unicodedata
import zipfile
from pathlib import Path

from docx import Document
from docx.shared import Pt
import pymupdf


ROOT = Path(r"H:\Amin_gouda\PAPER_v7_REWRITE")
OUT = ROOT / "IJFM_SUBMISSION_LATEX"
ZIP_PATH = Path(r"C:\Users\M.Amin\Downloads\els-cas-templates.zip")
DECL_SRC = Path(r"C:\Users\M.Amin\Downloads\declarationStatement (1).docx")
RENDER_SCRIPT = Path(r"H:\Amin_gouda\scripts\render_academic_pdf.py")


# Complete ASCII LaTeX escape map for diacritics & symbols
UNICODE_TO_LATEX_BIB = {
    "á": r"\'{a}",
    "Á": r"\'{A}",
    "à": r"\`{a}",
    "ä": r'\"{a}',
    "ã": r"\~{a}",
    "é": r"\'{e}",
    "è": r"\`{e}",
    "ë": r'\"{e}',
    "í": r"\'{\i}",
    "î": r"\^{\i}",
    "ï": r'\"{\i}',
    "ó": r"\'{o}",
    "ò": r"\`{o}",
    "ö": r'\"{o}',
    "ø": r"\o{}",
    "ú": r"\'{u}",
    "ü": r'\"{u}',
    "ñ": r"\~{n}",
    "ç": r"\c{c}",
    "Ç": r"\c{C}",
    "č": r"\v{c}",
    "ň": r"\v{n}",
    "ř": r"\v{r}",
    "š": r"\v{s}",
    "ś": r"\'{s}",
    "ğ": r"\u{g}",
    "ı": r"{\i}",
    "γ": r"$\gamma$",
    "–": "--",
    "—": "---",
    "−": "-",
    "’": "'",
    "“": "``",
    "”": "''",
    "\u00a0": " ",
}

UNICODE_TO_LATEX_TEX = {
    "á": r"\'{a}",
    "é": r"\'{e}",
    "í": r"\'{\i}",
    "ó": r"\'{o}",
    "ö": r'\"{o}',
    "ø": r"\o{}",
    "ú": r"\'{u}",
    "ü": r'\"{u}',
    "ç": r"\c{c}",
    "ğ": r"\u{g}",
    "ı": r"{\i}",
    "č": r"\v{c}",
    "ř": r"\v{r}",
    "–": "--",
    "—": "---",
    "−": r"$-$",
    "±": r"$\pm$",
    "×": r"$\times$",
    "≤": r"$\le$",
    "≥": r"$\ge$",
    "°": r"\textdegree{}",
    "α": r"$\alpha$",
    "β": r"$\beta$",
    "Δ": r"$\Delta$",
    "τ": r"$\tau$",
    "ε": r"$\epsilon$",
    "∞": r"$\infty$",
    "γ": r"$\gamma$",
    "→": r"$\rightarrow$",
    "↔": r"$\leftrightarrow$",
    "§": r"\S{}",
    "’": "'",
    "‘": "`",
    "“": "``",
    "”": "''",
    "\u00a0": " ",
}


def norm_author(a: str) -> str:
    """Normalize surname (UTF-8 or LaTeX-escaped) to lowercase plain ASCII for matching."""
    s = a.strip()
    s = re.sub(r"\\['`^\"~cuv]\{([^}]+)\}", r"\1", s)
    s = s.replace(r"\o{}", "o").replace(r"{\i}", "i").replace(r"\i", "i")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii")
    s = s.lower().replace("’", "'").strip()
    if s.startswith("de sant"):
        return "de sant'anna"
    return s


def to_ascii_bib(s: str) -> str:
    for k, v in UNICODE_TO_LATEX_BIB.items():
        s = s.replace(k, v)
    return s


def protect_title_tokens(title: str) -> str:
    """Protect proper nouns, acronyms, and italicized species in BibTeX titles."""
    # Italicize taxonomic/special phrases from markdown *...*
    title = re.sub(r'"([^"]+)"', r"``\1''", title)
    title = re.sub(r"\*([^*]+)\*", lambda m: r"\textit{" + m.group(1) + "}", title)
    # Protect key acronyms and proper nouns outside existing braces
    protect_words = [
        "PDO", "ALP", "16S", "rRNA", "rDNA", "DNA", "RNA", "LC-MS/(MS)",
        "MMUPHin", "SIAMCAT", "MetaPhlAn", "CRC-TrustBench", "cFMD",
        "Herve", "Gouda", "Cheddar", "Grana Padano", "Parmigiano Reggiano",
        "Pecorino", "Siciliano", "Fiore Sardo", "Mozzarella di Bufala Campana",
        "Salers", "Vermont", "Irish", "Italian", "Spanish", "Austrian",
        "French", "Chinese", "Mexican", "Arabia", "European Union",
        "cFMD", "SegataLab/cFMD", "FDA",
    ]
    for w in protect_words:
        if w in title and ("{" + w + "}") not in title:
            title = title.replace(w, "{" + w + "}")
    # Also protect any acronym >= 2 uppercase letters (avoid double-bracing)
    return title


def parse_authors_to_bibtex(authors_str: str) -> str:
    """Convert 'Surname, I., Surname2, I2., et al.' into BibTeX 'and'-separated form."""
    s = authors_str.strip()
    has_etal = False
    if s.endswith(", et al.") or s.endswith(", et al"):
        has_etal = True
        s = re.sub(r",?\s*et al\.?$", "", s).strip()
    elif s.endswith("et al.") or s.endswith("et al"):
        has_etal = True
        s = re.sub(r"\s*et al\.?$", "", s).strip()

    # Handle EFSA corporate author prefix
    s = s.replace("EFSA (European Food Safety Authority),", "{EFSA (European Food Safety Authority)},")

    # Split into author units: each unit is 'Surname, Initials.' or '{Org}'
    parts = [p.strip() for p in s.split(",") if p.strip()]
    authors = []
    i = 0
    while i < len(parts):
        cur = parts[i]
        if cur.startswith("{") and cur.endswith("}"):
            authors.append(cur)
            i += 1
        elif i + 1 < len(parts):
            authors.append(f"{cur}, {parts[i + 1]}")
            i += 2
        else:
            authors.append(cur)
            i += 1
    if has_etal:
        authors.append("others")
    return " and ".join(authors)


def make_bib_key(authors_str: str, year: str, used_keys: set[str]) -> str:
    if authors_str.startswith("EFSA"):
        base = "EFSA"
    else:
        lead = authors_str.split(",")[0].strip()
        # Handle "de Sant'Anna" -> "deSantAnna"
        cleaned = (
            lead.replace("de Sant'Anna", "deSantAnna")
            .replace("O'Sullivan", "OSullivan")
            .replace("'", "")
            .replace("-", "")
            .replace(" ", "")
        )
        # Strip accents for key
        rep = {"á": "a", "ç": "c", "ğ": "g", "ø": "o", "ö": "o", "í": "i", "č": "c", "ř": "r", "é": "e"}
        for k, v in rep.items():
            cleaned = cleaned.replace(k, v)
        base = re.sub(r"[^A-Za-z]", "", cleaned)
    key = f"{base}{year}"
    if key in used_keys:
        suf = "b"
        while f"{key}{suf}" in used_keys:
            suf = chr(ord(suf) + 1)
        key = f"{key}{suf}"
    used_keys.add(key)
    return key


def build_references_bib(ref_lines: list[str]) -> tuple[str, dict[tuple[str, str], str]]:
    """Parse markdown reference bullets into pure-ASCII references.bib + lookup map."""
    entries = []
    cite_map: dict[tuple[str, str], str] = {}
    used_keys: set[str] = set()

    for line in ref_lines:
        raw = line[2:].strip() if line.startswith("- ") else line.strip()
        if not raw:
            continue
        m_doi = re.search(r"(https://doi\.org/\S+)\s*$", raw)
        doi = ""
        if m_doi:
            doi_url = m_doi.group(1)
            doi = doi_url.replace("https://doi.org/", "")
            core = raw[:m_doi.start()].strip()
        else:
            core = raw

        m_yr = re.search(r",\s*((?:19|20)\d{2})\.\s+", core)
        if not m_yr:
            raise ValueError(f"Could not parse year in reference: {raw}")
        authors_raw = core[:m_yr.start()].strip()
        year = m_yr.group(1)
        rest = core[m_yr.end():].strip()

        key = make_bib_key(authors_raw, year, used_keys)
        lead_surname = norm_author(authors_raw.split(",")[0].strip())
        if authors_raw.startswith("EFSA"):
            cite_map[("efsa", year)] = key
        cite_map[(lead_surname, year)] = key

        bib_author = to_ascii_bib(parse_authors_to_bibtex(authors_raw))

        # Parse title and venue
        if "*bioRxiv*" in rest:
            title_raw = rest.split("*bioRxiv*")[0].strip().rstrip(".")
            title_tex = to_ascii_bib(protect_title_tokens(title_raw))
            entry = (
                f"@misc{{{key},\n"
                f"  author = {{{bib_author}}},\n"
                f"  year = {{{year}}},\n"
                f"  title = {{{title_tex}}},\n"
                f"  howpublished = {{bioRxiv}},\n"
                f"  note = {{Preprint}},\n"
                f"  doi = {{{doi}}}\n"
                f"}}\n"
            )
        elif "*arXiv*" in rest:
            title_raw = rest.split("*arXiv*")[0].strip().rstrip(".")
            title_tex = to_ascii_bib(protect_title_tokens(title_raw))
            arxiv_id = doi.split("arxiv.")[-1] if "arxiv." in doi else ""
            entry = (
                f"@misc{{{key},\n"
                f"  author = {{{bib_author}}},\n"
                f"  year = {{{year}}},\n"
                f"  title = {{{title_tex}}},\n"
                f"  howpublished = {{arXiv}},\n"
                f"  eprint = {{{arxiv_id}}},\n"
                f"  archivePrefix = {{arXiv}},\n"
                f"  doi = {{{doi}}}\n"
                f"}}\n"
            )
        elif "*Zenodo*" in rest:
            title_raw = rest.split("*Zenodo*")[0].strip().rstrip(".")
            title_tex = to_ascii_bib(protect_title_tokens(title_raw))
            entry = (
                f"@misc{{{key},\n"
                f"  author = {{{bib_author}}},\n"
                f"  year = {{{year}}},\n"
                f"  title = {{{title_tex}}},\n"
                f"  howpublished = {{Zenodo}},\n"
                f"  note = {{[dataset]}},\n"
                f"  doi = {{{doi}}}\n"
                f"}}\n"
            )
        elif "International Organization for Standardization" in rest:
            title_raw = rest.split(". International Organization for Standardization")[0].strip().rstrip(".")
            title_tex = to_ascii_bib(protect_title_tokens(title_raw))
            entry = (
                f"@misc{{{key},\n"
                f"  author = {{{{ISO}}}},\n"
                f"  year = {{{year}}},\n"
                f"  title = {{{title_tex}}},\n"
                f"  howpublished = {{International Organization for Standardization, Geneva}}\n"
                f"}}\n"
            )
        elif "Algorithmic Learning in a Random World" in rest:
            entry = (
                f"@book{{{key},\n"
                f"  author = {{{bib_author}}},\n"
                f"  year = {{{year}}},\n"
                f"  title = {{Algorithmic Learning in a Random World}},\n"
                f"  edition = {{2nd}},\n"
                f"  publisher = {{Springer}},\n"
                f"  address = {{Cham}},\n"
                f"  doi = {{{doi}}}\n"
                f"}}\n"
            )
        else:
            m_j = re.match(r"^(.*)\s+\*([^*]+)\*\s+(.+?)\.?\s*$", rest)
            if not m_j:
                raise ValueError(f"Could not parse journal in reference: {rest}")
            title_raw = m_j.group(1).strip().rstrip(".")
            journal = to_ascii_bib(m_j.group(2).strip())
            vol_pages = m_j.group(3).strip()
            m_vp = re.match(r"^(\S+?),\s*(.+)$", vol_pages)
            if m_vp:
                vol = m_vp.group(1).strip()
                pages = to_ascii_bib(m_vp.group(2).strip().rstrip("."))
            else:
                vol = to_ascii_bib(vol_pages)
                pages = ""
            title_tex = to_ascii_bib(protect_title_tokens(title_raw))
            entry = (
                f"@article{{{key},\n"
                f"  author = {{{bib_author}}},\n"
                f"  year = {{{year}}},\n"
                f"  title = {{{title_tex}}},\n"
                f"  journal = {{{journal}}},\n"
                f"  volume = {{{vol}}},\n"
                + (f"  pages = {{{pages}}},\n" if pages else "")
                + (f"  doi = {{{doi}}}\n" if doi else "")
                + "}\n"
            )
        entries.append(entry)
    return to_ascii_bib("\n".join(entries)), cite_map


def escape_tex_text(txt: str) -> str:
    """Convert inline markdown & special Unicode characters in prose to LaTeX cleanly."""
    # Pre-normalize HTML/superscript math patterns directly into clean inline LaTeX BEFORE hold_math
    pre_subs = [
        (r"*I*<sup>2</sup>", r"$I^2$"),
        (r"*L*<sub>2</sub>", r"$L_2$"),
        (r"*τ*<sup>2</sup>", r"$\tau^2$"),
        (r"*B*<sub>eff</sub>", r"$B_{\mathrm{eff}}$"),
        (r"*w*<sub>meta</sub>", r"$w_{\mathrm{meta}}$"),
        (r"*w*<sub>CLR</sub>", r"$w_{\mathrm{CLR}}$"),
        (r"*ε* = 10<sup>−4</sup>", r"$\epsilon = 10^{-4}$"),
        (r"*n*<sub>1,*s*</sub>", r"$n_{1,s}$"),
        (r"*n*<sub>0,*s*</sub>", r"$n_{0,s}$"),
        (r"{0.01, 0.05, 0.2, 1.0}", r"$\{0.01, 0.05, 0.2, 1.0\}$"),
        (r"(> 0)", r"($> 0$)"),
        (r"3 × 10^5^", r"$3 \times 10^{5}$"),
        (r"raw > past.", r"raw $>$ past."),
        (r'"higher"', r"``higher''"),
        (r'"no call"', r"``no call''"),
    ]
    for a, b in pre_subs:
        txt = txt.replace(a, b)

    # Protect inline math $...$ first
    math_spans: list[str] = []

    def hold_math(m):
        expr = m.group(1)
        # Clean Unicode inside math just in case
        expr = expr.replace("−", "-").replace("≤", r"\le ").replace("≥", r"\ge ").replace("×", r"\times ")
        math_spans.append("$" + expr + "$")
        return f"ZZMATH{len(math_spans)-1}ZZ"

    s = re.sub(r"(?<!\\)\$([^\$\n]+?)(?<!\\)\$", hold_math, txt)

    # Protect URLs
    url_spans: list[str] = []

    def hold_url(m):
        url_spans.append(r"\url{" + m.group(0) + "}")
        return f"ZZURL{len(url_spans)-1}ZZ"

    s = re.sub(r"https?://\S+", hold_url, s)

    # Handle inline code backticks if any (Data availability uses backticks around DOI)
    code_spans: list[str] = []

    def hold_code(m):
        inner = m.group(1).replace("_", r"\_")
        code_spans.append(r"\texttt{" + inner + "}")
        return f"ZZCODE{len(code_spans)-1}ZZ"

    s = re.sub(r"`([^`]+)`", hold_code, s)

    # Remaining sub/sup fallback if any
    s = re.sub(r"<sub>(.*?)</sub>", lambda m: r"\textsubscript{" + m.group(1) + "}", s)
    s = re.sub(r"<sup>(.*?)</sup>", lambda m: r"\textsuperscript{" + m.group(1) + "}", s)

    # Escapes for LaTeX special chars in plain text
    s = s.replace("\\*", "ZZLITASTERISKZZ")
    s = s.replace("&", r"\&")
    s = s.replace("%", r"\%")
    s = s.replace("_", r"\_")

    # Bold and italic markdown
    s = re.sub(r"\*\*([^*]+)\*\*", lambda m: r"\textbf{" + m.group(1) + "}", s)
    s = re.sub(r"\*([^*]+)\*", lambda m: r"\textit{" + m.group(1) + "}", s)
    s = s.replace("ZZLITASTERISKZZ", "*")

    # Unicode replacements
    for k, v in UNICODE_TO_LATEX_TEX.items():
        s = s.replace(k, v)

    # Cross-references
    s = re.sub(r"\bTable 1\b", r"Table~\\ref{tab:cohort}", s)
    s = re.sub(r"\bTable 2\b", r"Table~\\ref{tab:benchmarks}", s)
    s = re.sub(r"\bTable 3\b", r"Table~\\ref{tab:conformal}", s)
    s = re.sub(r"\bFig\. 1([A-C–-]+)", r"Fig.~\\ref{fig:cohort}\1", s)
    s = re.sub(r"\bFig\. 1\b", r"Fig.~\\ref{fig:cohort}", s)
    s = re.sub(r"\bFig\. 2([A-B–-]+)", r"Fig.~\\ref{fig:re}\1", s)
    s = re.sub(r"\bFig\. 2\b", r"Fig.~\\ref{fig:re}", s)
    s = re.sub(r"\bFig\. 3([A-C–-]+)", r"Fig.~\\ref{fig:parity}\1", s)
    s = re.sub(r"\bFig\. 3\b", r"Fig.~\\ref{fig:parity}", s)
    s = re.sub(r"\bFig\. 4([A-C–-]+)", r"Fig.~\\ref{fig:conformal}\1", s)
    s = re.sub(r"\bFig\. 4\b", r"Fig.~\\ref{fig:conformal}", s)
    s = re.sub(r"\bFig\. 5([A-C–-]+)", r"Fig.~\\ref{fig:guilds}\1", s)
    s = re.sub(r"\bFig\. 5\b", r"Fig.~\\ref{fig:guilds}", s)
    s = re.sub(r"\bFig\. 6\b", r"Fig.~\\ref{fig:heatmap}", s)
    s = re.sub(r"\bFig\. 7([A-D–-]+)", r"Fig.~\\ref{fig:pca}\1", s)
    s = re.sub(r"\bFig\. 7\b", r"Fig.~\\ref{fig:pca}", s)

    s = s.replace("Section 3.1", r"Section~\ref{sec:res_bench}")
    s = s.replace("Section 3.2", r"Section~\ref{sec:res_conf}")
    s = s.replace("Section 3.3", r"Section~\ref{sec:res_perm}")
    s = s.replace("Section 3.4", r"Section~\ref{sec:res_parity}")
    s = s.replace("Section 3.5", r"Section~\ref{sec:res_conformal}")
    s = s.replace("Section 3.6", r"Section~\ref{sec:res_guilds}")
    s = s.replace("Section 2.4", r"Section~\ref{sec:met_stats}")
    s = s.replace("Section 1.1", r"Section~\ref{sec:intro_alp}")
    s = s.replace("Section 2.3", r"Section~\ref{sec:met_models}")
    s = s.replace("Section 3.7", r"Section~\ref{sec:res_pca}")
    s = s.replace("(Eq. 1;", r"(Eq.~(\ref{eq:clr});")
    s = s.replace("(Eq. 2)", r"(Eq.~(\ref{eq:fusion}))")
    s = s.replace("(Eq. 2;", r"(Eq.~(\ref{eq:fusion});")
    s = s.replace("(Eq. 3)", r"(Eq.~(\ref{eq:auroc_within}))")
    s = s.replace("(Eq. 4;", r"(Eq.~(\ref{eq:pboot});")
    s = s.replace("(Eq. 3--4;", r"(Eqs.~(\ref{eq:auroc_within})--(\ref{eq:pboot});")

    # Restore protected spans
    for i, sp in enumerate(code_spans):
        s = s.replace(f"ZZCODE{i}ZZ", sp)
    for i, sp in enumerate(url_spans):
        s = s.replace(f"ZZURL{i}ZZ", sp)
    for i, sp in enumerate(math_spans):
        s = s.replace(f"ZZMATH{i}ZZ", sp)
    return s


def resolve_single_cite(tok: str, cite_map: dict[tuple[str, str], str]) -> list[str]:
    """Resolve e.g. "Wirbel et al., 2019, 2021" or "Porcellato and Skeie, 2016" to BibTeX keys."""
    tok = tok.strip()
    m_all_yrs = re.findall(r"\b((?:19|20)\d{2})\b", tok)
    if not m_all_yrs:
        return []
    # Extract author head before the first year or comma
    head = tok.split(",")[0].strip()
    head = re.sub(r"\s+et\s+al\.?$", "", head).strip()
    head = re.sub(r"\s+and\s+[A-Z].*$", "", head).strip()
    # Normalize
    head_l = norm_author(head)
    keys = []
    for yr in m_all_yrs:
        k = cite_map.get((head_l, yr))
        if not k:
            raise KeyError(f"Unresolved citation token: '{tok}' (author='{head_l}', year='{yr}')")
        keys.append(k)
    return keys


def convert_citations_in_tex(tex_str: str, cite_map: dict[tuple[str, str], str]) -> str:
    """Convert narrative and parenthetical Author (Year) / (Author, Year; ...) citations to natbib commands."""
    # First handle mixed/special parenthetical citations cleanly:
    specials = [
        (r"(ISO, 2013; EFSA et al., 2021)", r"\citep{ISO2013,EFSA2021}"),
        (r"(cf. Dobrovolny et al., 2022)", r"\citep[cf.][]{Dobrovolny2022}"),
        (r"(313 SGBs; 12 matching Salter et al., 2014)", r"(313 SGBs; 12 matching \citealp{Salter2014})"),
        (r"following Irlinger et al. (2024)", r"following \citet{Irlinger2024}"),
    ]
    for old, new in specials:
        tex_str = tex_str.replace(old, new)

    # Narrative citations: Author (Year) or Author1 and Author2 (Year) or Author et al. (Year) or Author et al. (Year1, Year2)
    def repl_narrative(m):
        au_part = m.group(1)
        yrs = m.group(2)
        yr_list = re.findall(r"\b(?:19|20)\d{2}\b", yrs)
        head = re.sub(r"\s+et\s+al\.?$", "", au_part).strip()
        head = re.sub(r"\s+and\s+[A-Z].*$", "", head).strip()
        head_l = norm_author(head)
        keys = []
        for yr in yr_list:
            k = cite_map.get((head_l, yr))
            if not k:
                raise KeyError(f"Unresolved narrative cite: {m.group(0)} -> {head_l}")
            keys.append(k)
        return r"\citet{" + ",".join(keys) + "}"

    # Careful regex for narrative citations not inside parens
    narr_pat = (
        r"\b((?:de\s+Sant'Anna|O'Sullivan|Van\s+Hoorde|Escobar-Zepeda|Arraiz-Fernandez|Blanco-M\\'{i}guez|"
        r"Blanco-Míguez|[A-Z][A-Za-z\\'{}\-]+)"
        r"(?:\s+and\s+[A-Z][A-Za-z\\'{}\-]+|\s+et\s+al\.)?)\s*\(((?:19|20)\d{2}(?:,\s*(?:19|20)\d{2})*)\)"
    )
    tex_str = re.sub(narr_pat, repl_narrative, tex_str)

    # Parenthetical groups containing Author, Year (; Author, Year)* with optional non-cite prefixes/suffixes
    def repl_paren(m):
        inner = m.group(1)
        # Skip if already contains natbib commands or does not contain a year
        if r"\cite" in inner or not re.search(r"(?<!\.)\b(?:19|20)\d{2}\b", inner):
            return m.group(0)
        # Must look like citations: Author, Year
        segs = [s.strip() for s in inner.split(";")]
        # Check if every seg or tail seg looks like a citation
        cite_segs = []
        non_cite_segs = []
        for seg in segs:
            if re.search(r"[A-Za-z].*,\s*(?<!\.)\b(?:19|20)\d{2}\b", seg) and not any(
                bad in seg for bad in ["Table", "Fig.", "Section", "Eq.", "mixed", "profiles", "keys", "cells", "pairs", "studies", "samples", "build", "BioProject", "PRJ", "DOI", "AUROC", "SHAP", "p =", "n =", "CI", "cov.", "target", "abstain"]
            ):
                # Also allow prefix inside same semicolon clause? e.g. "86.7% inside UNINA" won't match above
                # Handle prefix like "0.695 vs. 0.708 CLR" -> no author comma year
                # Handle "52--56 \textdegree{}C in hard Italian cheeses; Valentino et al., 2025; Bettera et al., 2026"
                # Handle "primary; Breiman, 1996"
                # Handle "pseudocount $\epsilon$ = 10$^{-4}$ on 0--100\% abundances) ... (Eq. (1); Gloor et al., 2017)"
                keys = resolve_single_cite(seg, cite_map)
                if keys:
                    cite_segs.extend(keys)
                    continue
            # Check if only the end after a comma is not a cite vs prefix
            non_cite_segs.append(seg)

        if not cite_segs:
            return m.group(0)
        # If there are both non_cite_segs (leading) and cite_segs, render (non_cite; \citealp{keys})
        if non_cite_segs:
            # Handle trailing non-cite text? In our manuscript non-cite context is always leading!
            return "(" + "; ".join(non_cite_segs) + r"; \citealp{" + ",".join(cite_segs) + "})"
        return r"\citep{" + ",".join(cite_segs) + "}"

    # Run iteratively for simple innermost parentheses containing citations
    tex_str = re.sub(r"\(([^()\n]+)\)", repl_paren, tex_str)
    # Also handle nested paren like (Eq.~(\ref{eq:clr}); Gloor et al., 2017) where inner Eq. has (\ref{...})
    tex_str = tex_str.replace(r"(Eq.~(\ref{eq:clr}); Gloor et al., 2017)", r"(Eq.~(\ref{eq:clr}); \citealp{Gloor2017})")
    tex_str = tex_str.replace(r"(Fig.~\ref{fig:parity}B; Supplementary Table S4)", r"(Fig.~\ref{fig:parity}B; Supplementary Table S4)")
    tex_str = tex_str.replace("and \\citealp{", "; \\citealp{")
    return tex_str


def build_table1_tex(cite_map: dict[tuple[str, str], str]) -> str:
    rows = [
        ("GardonH\\_2025", "---", "116", "16", "132", "126 (0)", "0", "Cow, Goat, Sheep", "Cooked, Uncooked", r"\citet{Gardon2025}"),
        ("CM\\_UNINA\\_FFOOD", "UNINA", "116", "3", "119", "38 (0)", "10", "Cow, Mixed, Sheep", "Cooked, \\textit{Pasta filata}, Semi-cooked, Uncooked", r"\citet{Dey2026}"),
        ("UNINA\\_SM\\_2025", "UNINA", "74", "25", "99", "78 (0)", "3", "Cow, Goat, Mixed, Sheep", "Cooked, \\textit{Pasta filata}, Semi-cooked, Uncooked, Unrep.", r"\citet{Dey2026}"),
        ("FalardeauJ\\_2023", "---", "16", "40", "56", "15 (0)", "0", "Cow", "Uncooked", r"\citet{Falardeau2023}"),
        ("MASTER\\_WP4\\_UNINA\\_1", "UNINA", "45", "11", "56", "13 (0)", "13", "Cow, Mixed, Sheep", "Cooked, \\textit{Pasta filata}, Semi-cooked, Uncooked", r"\citet{Carlino2024,Dey2026}"),
        ("WalshAM\\_2020", "---", "19", "36", "55", "14 (9)", "0", "Cow", "Semi-cooked, Uncooked, Unrep.", r"\citet{Walsh2020}"),
        ("DeFilippisF\\_xxxx", "UNINA", "34", "17", "51", "34 (0)", "3", "Cow, Mixed, Sheep", "Cooked, \\textit{Pasta filata}, Semi-cooked, Uncooked, Unrep.", r"\citet{Dey2026}"),
        ("SantAnnaMF\\_2025", "---", "24", "8", "32", "3 (0)", "0", "Cow", "Unrep.", r"\citet{deSantAnna2025}"),
        ("WolfeBE\\_2014", "---", "16", "6", "22", "21 (0)", "0", "Cow, Goat", "Cooked, Semi-cooked, Uncooked, Unrep.", r"\citet{Wolfe2014}"),
        ("SaakC\\_2023", "---", "6", "12", "18", "3 (0)", "0", "Cow", "Unrep.", r"\citet{Saak2023}"),
        ("FontanaF\\_2023", "---", "128", "0", "128", "128 (128)", "0", "Mixed", "Unrep.", r"\citet{Fontana2023}"),
        ("MASTER\\_WP4\\_UNINA\\_2", "UNINA", "48", "0", "48", "2 (0)", "48", "Cow", "\\textit{Pasta filata}", r"\citet{Carlino2024,Dey2026}"),
        ("BertuzziAS\\_2018", "---", "0", "42", "42", "42 (42)", "0", "Cow", "Unrep.", r"\citet{Bertuzzi2018}"),
        ("PorcellatoD\\_2016", "---", "0", "12", "12", "12 (12)", "0", "Cow", "Cooked", r"\citet{Porcellato2016}"),
        ("QuigleyL\\_2016", "---", "0", "10", "10", "10 (10)", "0", "Cow", "Cooked", r"\citet{Quigley2016}"),
        ("MASTER\\_WP4\\_TEAGASC\\_1", "---", "0", "8", "8", "1 (0)", "0", "Water buffalo", "\\textit{Pasta filata}", r"\citet{Carlino2024,Dey2026}"),
        ("YangC\\_2021", "---", "6", "0", "6", "6 (4)", "0", "Cow, Yak", "Cooked, Uncooked", r"\citet{Yang2021}"),
        ("LeechJ\\_2020", "---", "2", "0", "2", "2 (2)", "0", "Cow", "Unrep.", r"\citet{Leech2020}"),
        ("MilaniC\\_2019", "---", "2", "0", "2", "1 (0)", "0", "Cow", "Cooked", r"\citet{Milani2019}"),
        ("QuijadaN\\_2022", "---", "2", "0", "2", "1 (0)", "0", "Cow", "Cooked", r"\citet{Quijada2022}"),
        ("EscobarZepedaA\\_2016", "---", "1", "0", "1", "1 (0)", "0", "Cow", "Uncooked", r"\citet{EscobarZepeda2016}"),
        ("YasirM\\_2023", "---", "1", "0", "1", "1 (0)", "0", "Cow", "Uncooked", r"\citet{Yasir2023}"),
    ]
    lines = [
        r"\begin{table}[width=\linewidth,cols=10,pos=htbp]",
        r"\caption{Strict cFMD v1.3.2 cohort ($N = 902$) after BioSample provenance audit and exclusions.}\label{tab:cohort}",
        r"\scriptsize",
        r"\setlength{\tabcolsep}{2.5pt}",
        r"\begin{tabular*}{\tblwidth}{@{\extracolsep{\fill}} llrrrrr>{\raggedright\arraybackslash}p{1.8cm}>{\raggedright\arraybackslash}p{2.7cm}>{\raggedright\arraybackslash}p{2.0cm} @{}}",
        r"\toprule",
        r"Study (cFMD code) & \shortstack[l]{Lab\\group} & Raw & Past. & $n$ & \shortstack[r]{Keys\\(no name)} & \shortstack[r]{Opt.\\therm.} & Milk species & Curd technology & Primary source \\",
        r"\midrule",
    ]
    for r in rows:
        lines.append(" & ".join(r) + r" \\")
    lines.extend([
        r"\midrule",
        r"\textbf{Total} & \textbf{18 groups} & \textbf{656} & \textbf{246} & \textbf{902} & \textbf{552 (207)} & \textbf{77} & \textbf{5 species + mixed} & \textbf{4 technologies + Unrep.} & --- \\",
        r"\bottomrule",
        r"\end{tabular*}",
        r"\vspace{4pt}",
        r"\footnotesize\noindent\textit{Notes:} Keys (no name) = total product keys (keys defaulting to sample ID). Opt.\ therm.\ = raw profiles permitting optional thermization in cFMD metadata. Unrep.\ = unreported. --- = study is its own laboratory group. \citet{Walsh2020} additionally describe cow, goat, and sheep milk (cFMD lists cow).",
        r"\end{table}",
    ])
    return "\n".join(lines)


def build_table2_tex() -> str:
    rows = [
        (r"\textbf{Confirmatory 1:} 5-fold CV, UNINA\_SM\_2025 (99 $|$ 78)", "Single study", "0.8954", "Learned stack 0.9524", "+0.0570 [+0.0066, +0.1277]", "0.0234", "0.1170"),
        (r"\textbf{Confirmatory 2:} 5-fold CV, DeFilippisF\_xxxx (51 $|$ 34)", "Single study", "0.9438", "Learned stack 0.9031", "$-$0.0407 [$-$0.1430, +0.0374]", "0.3064", "0.9191"),
        (r"\textbf{Confirmatory 3:} 5-fold CV, WolfeBE\_2014 (22 $|$ 21)", "Single study", "0.8229", "Learned stack 0.8750", "+0.0521 [$-$0.1412, +0.2377]", "0.5645", "1.0000"),
        (r"\textbf{Confirmatory 4:} 18-lab LGO (902 $|$ 552)", "Within-study", "0.7458", "Learned stack 0.8290", "+0.0832 [+0.0068, +0.1551]", "0.0318", "0.1272"),
        (r"\textbf{Confirmatory 5:} UNINA $\rightarrow$ other labs (315 $|$ 182)*", "Within-study", "0.6959", "Learned stack 0.8556", "+0.1597 [+0.0822, +0.2449]", "0.0002", r"\textbf{0.0012}"),
        (r"\textbf{Confirmatory 6:} Other labs $\rightarrow$ UNINA (325 $|$ 163)", "Within-study", "0.8230", "Learned stack 0.8409", "+0.0179 [$-$0.0722, +0.1123]", "0.8059", "1.0000"),
        (r"\textit{Exploratory:} 10-mixed 5-fold CV (640 $|$ 345)", "Within-study", "0.7699", "Learned stack 0.8337", "+0.0637 [$-$0.0442, +0.1582]", "0.1898", "---"),
        (r"\textit{Held-out lab:} WolfeBE\_2014 (22 $|$ 21)", "Lab LGO", "0.7292", "Learned stack 0.9792", "+0.2500 [+0.0588, +0.4939]", "0.0048", "---"),
        (r"\textit{Held-out lab:} SantAnnaMF\_2025 (32 $|$ 3)*", "Lab LGO", "0.5000", "Learned stack 0.8385", "+0.3385 [+0.2500, +0.4135]", "0.0003", "---"),
        (r"\textit{Held-out lab:} GardonH\_2025 (132 $|$ 126)*", "Lab LGO", "0.6616", "Learned stack 0.8642", "+0.2026 [+0.1095, +0.3016]", "0.0002", "---"),
        (r"\textit{Held-out lab:} FalardeauJ\_2023 (56 $|$ 15)", "Lab LGO", "0.5000", "Learned stack 0.6406", "+0.1406 [$-$0.3922, +0.5000]", "0.4973", "---"),
        (r"\textit{Held-out lab:} UNINA (373 $|$ 165)", "Within-study", "0.8230", "Learned stack 0.8409", "+0.0179 [$-$0.0722, +0.1123]", "0.8059", "---"),
        (r"\textit{Held-out lab:} SaakC\_2023 (18 $|$ 3)*", "Lab LGO", "0.5000", "Learned stack 0.5139", "+0.0139 [$-$0.0278, +0.0556]", "0.6718", "---"),
        (r"\textit{Held-out lab:} WalshAM\_2020 (55 $|$ 14)", "Lab LGO", "0.9320", "Learned stack 0.8626", "$-$0.0694 [$-$0.2976, +0.0769]", "0.7364", "---"),
    ]
    lines = [
        r"\begin{table}[width=\linewidth,cols=7,pos=htbp]",
        r"\caption{Confirmatory Holm--Bonferroni family ($m = 6$), exploratory multi-study fusion benchmarks, and held-out mixed-laboratory LGO contrasts.}\label{tab:benchmarks}",
        r"\scriptsize",
        r"\setlength{\tabcolsep}{2.5pt}",
        r"\begin{tabular*}{\tblwidth}{@{\extracolsep{\fill}} >{\raggedright\arraybackslash}p{4.2cm}lrlrrr @{}}",
        r"\toprule",
        r"Contrast ($n$ $|$ product keys) & Scope & \shortstack[r]{Baseline\\(recipe)} & Comparator & $\Delta$AUROC [95\% CI] & $p_{\mathrm{boot}}$ & $p_{\mathrm{holm}}$ \\",
        r"\midrule",
    ]
    for r in rows:
        lines.append(" & ".join(r) + r" \\")
    lines.extend([
        r"\bottomrule",
        r"\end{tabular*}",
        r"\vspace{4pt}",
        r"\footnotesize\noindent\textit{Notes:} Asterisks (*) mark contrasts or studies lacking starter culture (and curd technology in SantAnnaMF\_2025 and SaakC\_2023), lowering recipe baselines toward 0.50. Bootstraps hold fitted models fixed; CIs and $p$-values for 3-key labs (SantAnnaMF\_2025, SaakC\_2023) are descriptive only. Other exploratory contrasts are in Supplementary Table S5.",
        r"\end{table}",
    ])
    return "\n".join(lines)


def build_table3_tex() -> str:
    rows = [
        ("Within UNINA (72.2/10.2; 89)", "CLR logistic reg.", "0.879", "0.858", "0.976", "1.46", "45.8", "0.0", "71.5"),
        ("Within UNINA (72.2/10.2; 89)", "Learned stacking", r"\textbf{0.923}", r"\textbf{0.916}", "0.953", "1.26", "26.0", "0.0", "85.1"),
        (r"Lab shift: UNINA $\rightarrow$ others, mixed (116.8/22.4; 315)", "CLR logistic reg.", "0.745", r"\textbf{0.594}", "0.998", "1.44", "43.7", "0.0", "54.9"),
        (r"Lab shift: UNINA $\rightarrow$ others, mixed (116.8/22.4; 315)", "Learned stacking", "0.846", r"\textbf{0.753}", "1.000", "1.47", "47.2", "0.0", "72.3"),
        (r"Lab shift: Others $\rightarrow$ UNINA, mixed (119.4/65.0; 325)", "CLR logistic reg.", "0.906", "0.980", r"\textbf{0.550}", "1.13", "13.2", "0.0", "89.2"),
        (r"Lab shift: Others $\rightarrow$ UNINA, mixed (119.4/65.0; 325)", "Learned stacking", "0.870", "0.890", r"\textbf{0.771}", "1.13", "13.0", "0.4", "85.2"),
        ("Technology shift: Uncooked held out (154.8/49.0; 277)", "CLR logistic reg.", r"\textbf{0.682}", "0.658", "0.736", "1.17", "19.2", "2.2", "62.1"),
        ("Technology shift: Semi-cooked held out (200.4/63.8; 78)", "CLR logistic reg.", r"\textbf{0.759}", "0.828", "0.636", "1.17", "16.9", "0.0", "71.0"),
        ("Technology shift: Cooked curd held out (158.8/65.2; 186)", "CLR logistic reg.", "0.981", "0.983", "0.964", "1.29", "28.8", "0.0", "95.4"),
        (r"Technology shift: \textit{Pasta filata} held out (177.2/78.4; 96)", "CLR logistic reg.", "0.946", "0.993", r"\textbf{0.489}", "1.14", "14.0", "0.0", "93.7"),
    ]
    lines = [
        r"\begin{table}[width=\linewidth,cols=9,pos=htbp]",
        r"\caption{Class-conditional conformal operating characteristics at $\alpha = 0.10$ within UNINA and under laboratory or curd-technology shifts (all-target UNINA $\rightarrow$ others rows: Supplementary Table S6).}\label{tab:conformal}",
        r"\scriptsize",
        r"\setlength{\tabcolsep}{2.5pt}",
        r"\begin{tabular*}{\tblwidth}{@{\extracolsep{\fill}} >{\raggedright\arraybackslash}p{4.4cm}lrrrrrrr @{}}",
        r"\toprule",
        r"Split ($n$ cal raw/past.; $n$ test) & Model & \shortstack[r]{Overall\\cov.} & \shortstack[r]{Raw\\cov.} & \shortstack[r]{Past.\\cov.} & \shortstack[r]{Mean\\set size} & \shortstack[r]{No call\\(\%)} & \shortstack[r]{Empty\\(\%)} & \shortstack[r]{Single-call\\acc.\ (\%)} \\",
        r"\midrule",
    ]
    for r in rows:
        lines.append(" & ".join(r) + r" \\")
    lines.extend([
        r"\bottomrule",
        r"\end{tabular*}",
        r"\end{table}",
    ])
    return "\n".join(lines)


FIG_BLOCKS = {
    "F1": (
        r"\begin{figure}[pos=!htbp]" + "\n"
        r"  \centering" + "\n"
        r"  \includegraphics[width=\textwidth,height=0.78\textheight,keepaspectratio]{figures/F1_cohort_and_confounds}" + "\n"
        r"  \caption{Cohort structure, recipe confounding, and non-sequencing benchmarks ($N = 902$). (A) Raw- and pasteurized-milk profiles per study; mixed studies in bold. (B) Raw-milk proportion by declared starter culture and curd technology, with $n$ per cell. (C) AUROC of sequencing-protocol, recipe-only, and CLR logistic regression models: within-study tiers left of the dashed divider, pooled LGO right.}\label{fig:cohort}" + "\n"
        r"\end{figure}"
    ),
    "F2": (
        r"\begin{figure}[pos=!htbp]" + "\n"
        r"  \centering" + "\n"
        r"  \includegraphics[width=\textwidth,height=0.78\textheight,keepaspectratio]{figures/F2_within_study_and_re_forest}" + "\n"
        r"  \caption{Confirmatory contrasts, laboratory heterogeneity, and permutation nulls. (A) Forest plot of the six Holm-adjusted confirmatory tests, the pooled LGO reference, the seven held-out mixed laboratories, and random-effects summaries (HKSJ 95\% CI and $p$) across 7 mixed laboratories and 10 mixed studies. (B) Permutation null distributions for CLR logistic regression: unconditional and recipe-matched within-study nulls, and the pooled null.}\label{fig:re}" + "\n"
        r"\end{figure}"
    ),
    "F3": (
        r"\begin{figure}[pos=!htbp]" + "\n"
        r"  \centering" + "\n"
        r"  \includegraphics[width=\textwidth,height=0.78\textheight,keepaspectratio]{figures/F3_model_parity_and_heterogeneity}" + "\n"
        r"  \caption{Model-family parity, sensitivity controls, and cross-laboratory heterogeneity under 18-group LGO. (A) Within-study AUROC of non-sequencing benchmarks, linear and tree-ensemble microbiome models, and four recipe--microbiome combiners. (B) Starter-SGB masking (CLR and presence/absence) and study-centering controls, pooled and within-study, against the 0.50 chance reference. (C) Within-study AUROC for each held-out mixed laboratory: recipe-only, CLR logistic regression, and learned stacking (asterisks: unreported starter culture).}\label{fig:parity}" + "\n"
        r"\end{figure}"
    ),
    "F4": (
        r"\begin{figure}[pos=!htbp]" + "\n"
        r"  \centering" + "\n"
        r"  \includegraphics[width=\textwidth,height=0.78\textheight,keepaspectratio]{figures/F4_conformal_lab_shift}" + "\n"
        r"  \caption{Class-conditional conformal performance under shift and PDO probe calls ($\alpha = 0.10$). (A) Overall, raw-milk, and pasteurized-milk coverage of the CLR splits in Table~\ref{tab:conformal} against the 90\% target. (B) No-call rate versus single-label accuracy for every split and model (within UNINA, laboratory and technology shifts; selected points labeled); the ``UNINA$\rightarrow$others all'' point uses all 529 non-UNINA targets (Supplementary Table S6). (C) Decisions on 200 optional-heat-treatment PDO cheeses (181 scored leave-lab-out, 19 unseen DecadtH\_2024).}\label{fig:conformal}" + "\n"
        r"\end{figure}"
    ),
    "F5": (
        r"\begin{figure}[pos=!htbp]" + "\n"
        r"  \centering" + "\n"
        r"  \includegraphics[width=\textwidth,height=0.78\textheight,keepaspectratio]{figures/F5_dairy_guilds_and_biomarkers}" + "\n"
        r"  \caption{Dairy guild attributions, taxon consistency, and matched-cell shifts. (A) Summed mean absolute SHAP values per guild across 586 SGBs; $n$ = SGBs per guild; kit-risk = SGBs flagged as possible reagent contaminants by genus match to \citet{Salter2014}, excluding \textit{Thermus}; shown where non-zero. (B) Mean LGO CLR coefficients ($\pm$SD) of the top 16 SHAP-ranked SGBs; color gives the coefficient sign, and numbers give the mixed studies (of 10) with a same-sign prevalence difference; (starter) marks SGBs masked in the starter control. (C) Product-pair-weighted raw minus pasteurized prevalence difference inside the 14 matched cells (cell counts raw $>$ past.\ / past.\ $>$ raw in parentheses); \textit{Streptococcus raffinosi}, absent from all 14 cells, is not shown.}\label{fig:guilds}" + "\n"
        r"\end{figure}"
    ),
    "F6": (
        r"\begin{figure}[pos=!htbp]" + "\n"
        r"  \centering" + "\n"
        r"  \includegraphics[width=\textwidth,height=0.78\textheight,keepaspectratio]{figures/F6_taxon_by_study_heatmap}" + "\n"
        r"  \caption{Per-study product prevalence difference (raw minus pasteurized, percentage points) for the top 16 SHAP-ranked SGBs plus two raw-milk NSLAB (\textit{Schleiferilactobacillus harbinensis}, \textit{Lacticaseibacillus rhamnosus}) in the 10 mixed studies ($n = 640$). Dots: taxon absent from both classes; color scale clipped at $\pm$75. Study labels give raw/pasteurized product keys; hatching: fewer than 5 product keys in one class; [starter]: SGB masked in the starter control. Right columns: mixed studies with higher raw vs.\ higher pasteurized prevalence, and the product-pair-weighted difference inside the 14 matched cells as a proportion (Supplementary Table S3C; ---, not tracked).}\label{fig:heatmap}" + "\n"
        r"\end{figure}"
    ),
    "F7": (
        r"\begin{figure}[pos=!htbp]" + "\n"
        r"  \centering" + "\n"
        r"  \includegraphics[width=\textwidth,height=0.78\textheight,keepaspectratio]{figures/F7_community_map_and_variance}" + "\n"
        r"  \caption{Community structure of CLR profiles. (A) Principal component analysis colored by laboratory group (circles, raw milk; triangles, pasteurized). (B) The same analysis after per-study centering; ellipses show 1 SD around the class means of the mixed studies. (C) Variance explained by the first 10 components, before and after centering. (D) Variance of each component explained by laboratory group, curd technology, starter culture, and milk treatment (one-way $R^2$) and by species richness (squared correlation), before centering.}\label{fig:pca}" + "\n"
        r"\end{figure}"
    ),
}


SECTION_LABELS = {
    "1. Introduction": "sec:intro",
    "1.1. Limits of raw-milk cheese verification": "sec:intro_alp",
    "1.2. Cheese microbiota, confounding, and multi-study transfer": "sec:intro_ecol",
    "1.3. Study aim": "sec:intro_aim",
    "2. Materials and methods": "sec:methods",
    "2.1. Cohort curation, BioSample provenance audit, and exclusions": "sec:met_cohort",
    "2.2. Validation design": "sec:met_val",
    "2.3. Non-sequencing benchmarks, compositional models, tree ensembles, and fusion": "sec:met_models",
    "2.4. Stratified AUROC, inference, meta-analysis, and permutations": "sec:met_stats",
    "2.5. Class-conditional conformal prediction and PDO probe": "sec:met_conf",
    "2.6. Dairy guilds, SHAP attributions, and software": "sec:met_guilds",
    "3. Results": "sec:results",
    "3.1. Cohort structure and non-sequencing benchmarks": "sec:res_bench",
    "3.2. Confirmatory contrasts, stacking recovery, and cross-laboratory heterogeneity": "sec:res_conf",
    "3.3. Unconditional and recipe-matched permutation nulls": "sec:res_perm",
    "3.4. Model-family parity, sensitivity controls, and laboratory heterogeneity": "sec:res_parity",
    "3.5. Conformal abstention within UNINA, shift failure, and PDO calls": "sec:res_conformal",
    "3.6. Dairy guilds and biomarker consistency across mixed studies and matched cells": "sec:res_guilds",
    "3.7. Community structure before and after study centering": "sec:res_pca",
    "4. Discussion": "sec:disc",
    "4.1. Genuine recipe-controlled signal versus pooled baseline inflation": "sec:disc_signal",
    "4.2. Stacking stabilization, linear parity, and cross-laboratory heterogeneity": "sec:disc_stack",
    "4.3. Thermal processing, ALP blindness, and microbial biomarkers": "sec:disc_thermal",
    "4.4. Conformal abstention under domain shift and PDO surveillance": "sec:disc_conf",
    "4.5. Limitations": "sec:disc_lim",
    "5. Conclusions": "sec:conc",
}


def convert_body_to_latex(body_md: str, cite_map: dict[tuple[str, str], str]) -> str:
    """Parse body sections after Keywords up to References into cas-sc LaTeX body."""
    start_idx = body_md.index("## 1. Introduction")
    end_idx = body_md.index("## Author disclosures and statements")
    core = body_md[start_idx:end_idx]

    lines = core.splitlines()
    out: list[str] = []
    i = 0
    in_enum = False

    def close_enum():
        nonlocal in_enum
        if in_enum:
            out.append(r"\end{enumerate}")
            out.append("")
            in_enum = False

    while i < len(lines):
        ln = lines[i].rstrip()
        s = ln.strip()

        if not s or s == "---":
            close_enum()
            i += 1
            continue

        # Skip markdown tables (we insert explicit cas-sc tables)
        if s.startswith("|"):
            close_enum()
            while i < len(lines) and lines[i].strip().startswith("|"):
                i += 1
            continue

        # Skip HTML fig-box divs (we insert explicit cas-sc figures)
        if s.startswith("<div class=\"fig-box\">"):
            close_enum()
            block = []
            while i < len(lines) and not lines[i].strip() == "</div>":
                block.append(lines[i])
                i += 1
            i += 1  # consume closing </div>
            txt_block = "\n".join(block)
            for fk in ("F1", "F2", "F3", "F4", "F5", "F6", "F7"):
                if fk + "_" in txt_block:
                    out.append(FIG_BLOCKS[fk])
                    out.append("")
                    break
            continue

        # Table captions & notes placeholders -> emit explicit cas-sc tables
        if s.startswith("**Table 1.**"):
            close_enum()
            out.append(build_table1_tex(cite_map))
            out.append("")
            i += 1
            while i < len(lines) and (not lines[i].strip() or lines[i].strip().startswith("|") or lines[i].strip().startswith("*Notes:*")):
                i += 1
            continue
        if s.startswith("**Table 2.**"):
            close_enum()
            out.append(build_table2_tex())
            out.append("")
            i += 1
            while i < len(lines) and (not lines[i].strip() or lines[i].strip().startswith("|") or lines[i].strip().startswith("*Notes:*")):
                i += 1
            continue
        if s.startswith("**Table 3.**"):
            close_enum()
            out.append(build_table3_tex())
            out.append("")
            i += 1
            while i < len(lines) and (not lines[i].strip() or lines[i].strip().startswith("|")):
                i += 1
            continue

        # Section headers
        if s.startswith("## "):
            close_enum()
            hdr = s[3:].strip()
            lbl = SECTION_LABELS.get(hdr, "")
            clean_hdr = re.sub(r"^\d+(?:\.\d+)*\.\s*", "", hdr)
            out.append(f"\\section{{{clean_hdr}}}" + (f"\\label{{{lbl}}}" if lbl else ""))
            out.append("")
            i += 1
            continue

        if s.startswith("### "):
            close_enum()
            hdr = s[4:].strip()
            lbl = SECTION_LABELS.get(hdr, "")
            clean_hdr = re.sub(r"^\d+(?:\.\d+)*\.\s*", "", hdr)
            out.append(f"\\subsection{{{clean_hdr}}}" + (f"\\label{{{lbl}}}" if lbl else ""))
            out.append("")
            i += 1
            continue

        # Display equations
        if s.startswith("$$"):
            close_enum()
            if r"\text{CLR}(x_i)_j" in s:
                out.extend([
                    r"\begin{equation}\label{eq:clr}",
                    r"\mathrm{CLR}(x_i)_j = \ln(x_{ij} + \epsilon) - \frac{1}{|S|} \sum_{k \in S} \ln(x_{ik} + \epsilon), \qquad j \in S, \quad \epsilon = 10^{-4}",
                    r"\end{equation}",
                    "",
                ])
            elif r"\hat{p}_{\text{EqLogit}}" in s:
                out.extend([
                    r"\begin{equation}\label{eq:fusion}",
                    r"\hat{p}_{\mathrm{EqLogit}} = \sigma\!\left(0.5\,\ell(\hat{p}_{\mathrm{meta}}) + 0.5\,\ell(\hat{p}_{\mathrm{CLR}})\right), \qquad \hat{p}_{\mathrm{Stack}} = \sigma\!\left(\hat{\beta}_0 + \hat{\beta}_{\mathrm{meta}}\,\ell(\hat{p}_{\mathrm{meta}}) + \hat{\beta}_{\mathrm{CLR}}\,\ell(\hat{p}_{\mathrm{CLR}})\right)",
                    r"\end{equation}",
                    "",
                ])
            elif r"\text{AUROC}_{\text{within}}" in s:
                out.extend([
                    r"\begin{align}",
                    r"\mathrm{AUROC}_{\mathrm{within}} &= \frac{\sum_{s \in \mathcal{M}} w_s \, \mathrm{AUROC}_s}{\sum_{s \in \mathcal{M}} w_s}, \qquad w_s = n_{1,s}\, n_{0,s}, \label{eq:auroc_within} \\",
                    r"p_{\mathrm{boot}} &= \min\!\left(1,\; \frac{2(k + 1)}{B_{\mathrm{eff}} + 1}\right) \label{eq:pboot}",
                    r"\end{align}",
                    "",
                ])
            elif r"\hat{q}_y" in s:
                out.extend([
                    r"\begin{equation}\label{eq:conformal}",
                    r"\hat{q}_y = \mathrm{Quantile}_{\mathrm{higher}}\!\left(\{s_i : y_i = y\}_{\mathrm{cal}};\; \frac{\lceil (n_y + 1)(1 - \alpha) \rceil}{n_y}\right), \qquad C(x) = \{\mathrm{Raw\ if\ } 1 - \hat{p} \le \hat{q}_1,\;\; \mathrm{Pasteurized\ if\ } \hat{p} \le \hat{q}_0\}",
                    r"\end{equation}",
                    "",
                ])
            i += 1
            continue

        # Numbered lists
        m_num = re.match(r"^(\d+)\.\s+(.*)$", s)
        if m_num:
            if not in_enum:
                out.append(r"\begin{enumerate}[1.]")
                in_enum = True
            item_tex = convert_citations_in_tex(escape_tex_text(m_num.group(2)), cite_map)
            out.append(r"\item " + item_tex)
            i += 1
            continue

        # Normal paragraph
        close_enum()
        p_tex = convert_citations_in_tex(escape_tex_text(s), cite_map)
        out.append(p_tex)
        out.append("")
        i += 1

    close_enum()
    return "\n".join(out)


def build_tex_document(md_text: str, cite_map: dict[tuple[str, str], str]) -> str:
    body_md, _ = md_text.split("## References", 1)
    m_abs = re.search(r"## Abstract\s+(.*?)\s+\*\*Keywords:", body_md, re.S)
    abs_tex = convert_citations_in_tex(escape_tex_text(m_abs.group(1).strip()), cite_map)
    m_kw = re.search(r"\*\*Keywords:\*\*\s*(.+)", body_md)
    kw_items = [escape_tex_text(x.strip()) for x in m_kw.group(1).split(";")]
    kw_tex = " \\sep\n  ".join(kw_items)

    body_latex = convert_body_to_latex(body_md, cite_map)

    preamble = r"""\documentclass[a4paper,fleqn]{cas-sc}
% Add 'review' to documentclass options (i.e. [a4paper,fleqn,review]) if double-spaced review layout is preferred.

\usepackage[utf8]{inputenc}
\usepackage[authoryear]{natbib}
\usepackage{lineno}

\shorttitle{Raw-milk cheese authentication from shotgun metagenomes}
\shortauthors{A.G.M. Ibrahim and M.A. Gouda}

\begin{document}
\let\WriteBookmarks\relax
\def\floatpagepagefraction{1}
\def\textpagefraction{.001}
\renewcommand{\topfraction}{0.9}
\renewcommand{\bottomfraction}{0.8}
\renewcommand{\textfraction}{0.07}
\renewcommand{\floatpagefraction}{0.7}
\setcounter{topnumber}{2}
\setcounter{bottomnumber}{2}
\setcounter{totalnumber}{4}
\makeatletter
\setlength{\@fptop}{0pt}
\setlength{\@fpsep}{12pt}
\setlength{\@fpbot}{0pt plus 1fil}
\makeatother

\title[mode=title]{Raw-milk cheese authentication from shotgun metagenomes: a cross-laboratory benchmark against declared cheese-making data}

\author[1]{Amin Gouda Mohamed Ibrahim}
\credit{Conceptualization, Data curation, Investigation, Supervision, Writing -- review \& editing}
\affiliation[1]{organization={Department of Dairy Science, Faculty of Agriculture, Suez Canal University},
                city={Ismailia},
                country={Egypt}}

\author[2]{Mohamed Amin Gouda}
\cormark[1]
\ead{[AUTHORS: insert email]}
\credit{Methodology, Software, Formal analysis, Data curation, Investigation, Visualization, Writing -- original draft, Writing -- review \& editing}
\affiliation[2]{organization={Northeastern University},
                city={Shenyang},
                country={China}}

\cortext[1]{Corresponding author.}

\begin{abstract}
""" + abs_tex + r"""
\end{abstract}

% Highlights are submitted as a separate editable file (Highlights_IJFM.docx) per IJFM Guide for Authors.

\begin{keywords}
  """ + kw_tex + r"""
\end{keywords}

\maketitle
\linenumbers

"""

    endmatter = r"""
\printcredits

\section*{Declaration of competing interest}
The authors declare that they have no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.

\section*{Funding}
[AUTHORS: insert grant statement or 'No specific grant received.']

\section*{Declaration of generative AI and AI-assisted technologies in the writing process}
[AUTHORS: declare AI tools and purpose, with full author responsibility.]

\section*{Acknowledgements}
[AUTHORS: insert or delete.]

\section*{Data availability}
Metagenomic profiles and metadata are in cFMD v1.3.2 \citep[DOI: \texttt{10.5281/zenodo.20745131};][]{Dey2026}. Scripts and summary tables are archived at \url{https://github.com/max-89/amin_gouda} [AUTHORS: add tagged Zenodo release DOI].

\section*{Appendix A. Supplementary data}
Supplementary material related to this article is provided in \texttt{Supplementary\_Material\_IJFM.pdf} (Supplementary Methods, Supplementary Fig.~S1, and Supplementary Tables S1--S6) and CSV tables \texttt{T1--T4}.

\bibliographystyle{cas-model2-names}
\bibliography{references}

\clearpage
\addtocounter{page}{-1}
\end{document}
"""
    return preamble + body_latex + endmatter


def create_highlights_docx(out_path: Path) -> None:
    hl_lines = (ROOT / "HIGHLIGHTS_IJFM_v7.md").read_text(encoding="utf-8").splitlines()
    bullets = [ln[2:].strip() for ln in hl_lines if ln.startswith("- ")]
    doc = Document()
    h = doc.add_heading("Highlights", level=1)
    for b in bullets:
        p = doc.add_paragraph(b, style="List Bullet")
        for run in p.runs:
            run.font.size = Pt(11)
    doc.save(out_path)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    figs_out = OUT / "figures"
    figs_out.mkdir(exist_ok=True)
    supp_out = OUT / "supplementary"
    supp_out.mkdir(exist_ok=True)

    # 1. Extract Elsevier CAS v2.4 files from zip
    with zipfile.ZipFile(ZIP_PATH) as z:
        for member in ["cas-sc.cls", "cas-common.sty", "cas-model2-names.bst"]:
            data = z.read(f"els-cas-templates/{member}")
            (OUT / member).write_bytes(data)
        thumbs_out = OUT / "thumbnails"
        thumbs_out.mkdir(exist_ok=True)
        for info in z.infolist():
            if info.filename.startswith("els-cas-templates/thumbnails/") and not info.is_dir():
                fn = Path(info.filename).name
                (thumbs_out / fn).write_bytes(z.read(info.filename))

    # 2. Copy all 5 publication figures (.pdf + .png)
    for stem in [
        "F1_cohort_and_confounds",
        "F2_within_study_and_re_forest",
        "F3_model_parity_and_heterogeneity",
        "F4_conformal_lab_shift",
        "F5_dairy_guilds_and_biomarkers",
        "F6_taxon_by_study_heatmap",
        "F7_community_map_and_variance",
        "FS1_cohort_flowchart",
    ]:
        for ext in (".pdf", ".png"):
            shutil.copy2(ROOT / "figures" / f"{stem}{ext}", figs_out / f"{stem}{ext}")

    # 3. Parse MANUSCRIPT_IJFM_v7.md -> references.bib & manuscript_ijfm_cas_sc.tex
    md_text = (ROOT / "MANUSCRIPT_IJFM_v7.md").read_text(encoding="utf-8")
    _, ref_sec = md_text.split("## References", 1)
    ref_lines = [ln for ln in ref_sec.splitlines() if ln.strip().startswith("- ")]
    bib_str, cite_map = build_references_bib(ref_lines)
    (OUT / "references.bib").write_text(bib_str, encoding="ascii")

    tex_str = build_tex_document(md_text, cite_map)
    (OUT / "manuscript_ijfm_cas_sc.tex").write_text(tex_str, encoding="utf-8")

    # 4. Companion IJFM submission files
    create_highlights_docx(OUT / "Highlights_IJFM.docx")
    shutil.copy2(DECL_SRC, OUT / "Declaration_of_Competing_Interests.docx")

    # Render Supplementary Material PDF via render_academic_pdf.py
    supp_pdf = OUT / "Supplementary_Material_IJFM.pdf"
    subprocess.run(
        [
            sys.executable,
            str(RENDER_SCRIPT),
            "--md",
            str(ROOT / "SUPPLEMENTARY_MATERIAL_IJFM_v7.md"),
            "--out",
            str(supp_pdf),
            "--mode",
            "full",
        ],
        check=True,
    )
    shutil.copy2(ROOT / "SUPPLEMENTARY_MATERIAL_IJFM_v7.md", supp_out / "SUPPLEMENTARY_MATERIAL_IJFM_v7.md")
    _sc = (supp_out / "SUPPLEMENTARY_MATERIAL_IJFM_v7.md").read_text(encoding="utf-8")
    _sc = _sc.replace('src="figures/', 'src="../figures/')
    _sc = re.sub(r"`tables/([A-Za-z0-9_]+)\.csv/\.md`", r"`\1.csv`", _sc)
    _sc = _sc.replace("## Supplementary Data Files (`tables/`)", "## Supplementary Data Files")
    (supp_out / "SUPPLEMENTARY_MATERIAL_IJFM_v7.md").write_text(_sc, encoding="utf-8")
    for csv_p in (ROOT / "tables").glob("*.csv"):
        shutil.copy2(csv_p, supp_out / csv_p.name)

    # 5. Checklist
    checklist = """# IJFM Submission Package Checklist (`cas-sc.cls`)

Local LaTeX binaries (`pdflatex`, `bibtex`) are not installed on this Windows machine, so `IJFM_SUBMISSION_LATEX/` is packaged ready to zip and upload directly to Overleaf or Elsevier Editorial Manager.

## Editorial Manager File Mapping
| Item Type | File | Notes |
|---|---|---|
| **Manuscript** | `manuscript_ijfm_cas_sc.tex` + `references.bib` + `cas-sc.cls` + `cas-common.sty` + `cas-model2-names.bst` + `thumbnails/` | Uses `\\linenumbers` after `\\maketitle`, booktabs tables, `cas-model2-names` bibliography, and IJFM end-matter order |
| **Figures (5)** | `figures/F1_*.pdf` .. `F5_*.pdf` (plus `.png`) | Vector PDFs preferred for `pdflatex`; `.png` copies included |
| **Highlights** | `Highlights_IJFM.docx` | Separate editable file; 5 bullets all `<= 85` chars |
| **Declaration of Interest** | `Declaration_of_Competing_Interests.docx` | Byte-identical copy of `declarationStatement (1).docx` |
| **Supplementary Material** | `Supplementary_Material_IJFM.pdf` + `supplementary/*.csv` | Supplementary Methods, Tables S1–S6, and CSV tables `T1–T4` |

## 6 Author-Supplied Items Still Marked `[AUTHORS: ...]`
1. Corresponding author e-mail (`\\ead{[AUTHORS: insert email]}`)
2. Exact Python package versions (`scikit-learn`, `XGBoost`, `LightGBM`, `SHAP`, `SciPy`)
3. Funding statement
4. Generative AI disclosure
5. Acknowledgements (insert or delete)
6. Tagged Zenodo release DOI for code repository
"""
    (OUT / "SUBMISSION_CHECKLIST.md").write_text(checklist, encoding="utf-8")
    print(f"Built LaTeX package cleanly at: {OUT}")
    doc = pymupdf.open(supp_pdf)
    print(f"Supplementary PDF: {len(doc)} pages, {supp_pdf.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
