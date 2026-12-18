# IJFM Submission Package Checklist (`cas-sc.cls`)

Local LaTeX binaries (`pdflatex`, `bibtex`) are not installed on this Windows machine, so `IJFM_SUBMISSION_LATEX/` is packaged ready to zip and upload directly to Overleaf or Elsevier Editorial Manager.

## Editorial Manager File Mapping
| Item Type | File | Notes |
|---|---|---|
| **Manuscript** | `manuscript_ijfm_cas_sc.tex` + `references.bib` + `cas-sc.cls` + `cas-common.sty` + `cas-model2-names.bst` + `thumbnails/` | Uses `\linenumbers` after `\maketitle`, booktabs tables, `cas-model2-names` bibliography, and IJFM end-matter order |
| **Figures (7 + Fig. S1)** | `figures/F1_*.pdf` .. `F7_*.pdf` and `FS1_*.pdf` (plus `.png`) | Vector PDFs preferred for `pdflatex`; `.png` copies included |
| **Highlights** | `Highlights_IJFM.docx` | Separate editable file; 5 bullets all `<= 85` chars |
| **Declaration of Interest** | `Declaration_of_Competing_Interests.docx` | Byte-identical copy of `declarationStatement (1).docx` |
| **Supplementary Material** | `Supplementary_Material_IJFM.pdf` + `supplementary/*.csv` | Supplementary Methods, Tables S1–S6, and CSV tables `T1–T4` |

## 6 Author-Supplied Items Still Marked `[AUTHORS: ...]`
1. Corresponding author e-mail (`\ead{[AUTHORS: insert email]}`)
2. Exact Python package versions (`scikit-learn`, `XGBoost`, `LightGBM`, `SHAP`, `SciPy`)
3. Funding statement
4. Generative AI disclosure
5. Acknowledgements (insert or delete)
6. Tagged Zenodo release DOI for code repository
