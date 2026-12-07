# Changelog: `paper_v7` → `paper_v7.1`

This release (`paper_v7.1/`) preserves every verified `v5` analysis result (`N = 902`, `22` studies, `18` laboratory groups) while updating the manuscript text (`MANUSCRIPT_IJFM_v7.1.md`), rendered PDF (`IJFM_Full_Manuscript_v7.1.pdf`), and Elsevier `cas-sc` LaTeX package (`IJFM_SUBMISSION_LATEX/`). `paper_v7/` remains untouched in this repository as the initial IJFM snapshot.

## 1. Scientific & Dairy-Microbiology Accuracy Refinements
- **Clearer ecological attribution in Section 1.2 (`Stellato et al., 2015`):** Clarified that curd fermentation kept cheese communities distinct from equipment swabs in the studied dairy plant even though core taxa were shared.
- **Guild attribution context in Section 3.6:** Added per-SGB attribution averages from `phase1_guild_summary_v3.csv` (`0.175` per SGB for starters and `0.051` per SGB for NSLAB, vs. `0.025` per SGB across the `313` ungrouped taxa constituting `53.4%` of retained features, whose `12` Salter-flagged taxa summed to `0.114`).
- **Prevalence definition & `*L. delbrueckii*` reversal in Section 3.6:** Explicitly labeled the mixed-study species rates as mean per-study product prevalences across the `10` mixed studies, and noted that rank-1 *Lactobacillus delbrueckii* reversed inside the `14` identical-recipe cells (`-0.041`, `3/5` cells; Supplementary Table S3C).
- **Core-vs.-rind mechanism in Section 4.3:** Explained why Core-to-Rind transfer succeeded (`0.8520` within studies; `0.8767` with starter masking) whereas Rind-to-Core fell (`0.6802`): shared milk-associated NSLAB span both compartments, whereas aerobic rind and brine communities weaken or invert inside the curd core.
- **Compositional weight sign flips & `*B. aurantiacum*` in Section 4.3:** Explained why negative CLR weights do not imply pasteurized-milk enrichment (since CLR enforces zero-sum weights conditional on co-occurring taxa and background richness), noting that *Brevibacterium aurantiacum* (`-0.146` LGO) leaned raw across `7/10` mixed studies and `11/13` informative identical-recipe cells, while rare absent-dominated features such as *Streptococcus raffinosi* (`0/10` vs. `1/10`) reflect lower bacterial richness in pasteurized cheeses. Also clarified factory pasteurization reduction of enterococci (`~4 log cfu/mL`, McAuley et al., 2015) and post-pasteurization enrichment context for *Thermus* (`2/10` vs. `2/10` in mixed cohorts).

## 2. Readability, Definitions, and Revision-Cleanliness Edits
- **Defined `AUROC` at first use in the Abstract** (`245` words total, within IJFM's `250`-word ceiling) and added plain-English glosses in Methods (`§§2.2–2.6`) and Introduction (`§§1.2–1.3`) for product-key grouping, CLR normalization, pair-weighted within-study AUROC, conditional permutation, and conformal abstention.
- **Removed revision-history phrasing** across the Abstract, Results (`§§3.1–3.3, 3.5`), Discussion (`§§4.2`), and Conclusions (`§5`).
- **Improved sentence rhythm and resolved vague pronouns** (`Intro` mean `25.0w`, max `42w`; `Methods` `21.7w`, max `41w`; `Results` `24.8w`, max `42w`; `Discussion` `24.0w`, max `40w`; `Conclusions` `22.1w`, max `32w`).

## 3. Automated Verification After Rebuild
- `scripts/audit_v7.py`: **19 / 19 gates PASS** (`Abstract = 245 words`, `83` references `1-to-1` matched with `0` uncited / `0` missing, `0` rhythm violations, all `v5` metric/HKSJ/Side-A/conformal/guild parity gates `PASS`).
- `scripts/build_ijfm_latex_package.py` + `scripts/verify_latex_package.py`: **ALL CHECKS PASSED (`0` failures)** (`83` BibTeX entries, `38` labels, `16` `\ref`s with `0` unresolved, Declaration SHA-256 matched, Supplementary PDF `6` pages).
