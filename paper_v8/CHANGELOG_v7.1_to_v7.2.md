# Changes from v7.1 to v7.2

No analysis, result value, or conclusion changed. This version changes figures and adds one descriptive section.

| Change | Where | Reason |
|---|---|---|
| Figs. 1-5 rebuilt at 190 mm width with text at 7 pt or larger | `figures/F1...F5` | Text printed at 3.25-3.53 pt at journal width before |
| New Fig. 6: taxon x study prevalence-difference heatmap | `figures/F6_taxon_by_study_heatmap` | Per-study direction of the top taxa in the 10 mixed studies |
| New Fig. 7: PCA of unscaled CLR profiles and variance shares | `figures/F7_community_map_and_variance` | Laboratory and recipe structure against milk treatment |
| New Results 3.7 and one Methods 2.6 sentence | manuscript | Reports and defines the Fig. 7 values |
| New Supplementary Fig. S1: cohort curation flow | supplement, cited in 2.1 | 954 - 52 = 902; 201 - 1 = 200 |

Scripts: `scripts/rebuild_f1_f5_190mm.py` (Figs. 1-5) and `scripts/rebuild_p1_p2_p4_p5_190mm.py` (Figs. 6, 7, S1).

## Layout fixes (2026-12-08)

| Change | Reason |
|---|---|
| Figures may fill more of a page and are capped at 78% of text height | Figs. 2-7 had been pushed to the end of the PDF |
| Figure boxes for Figs. 2 and 4 moved next to their first citation | Figures now sit on or 1-4 pages after their first citation |
| Float pages start at the top | Removed blank space above figures |
| Page total written after all floats | Footer read "Page 17 of 16" |
| Tables 1-3 narrowed (smaller font, wrapped first column, two-line headers) | Tables 2 and 3 ran past the right margin |
| Heatmap (Fig. 6) shows white numbers on dark hatched cells | Low contrast in hatched cells |
No value changed. One text edit: the Appendix A line now lists Supplementary Fig. S1.

## Integrity-review fixes (2026-12-15)

An independent review traced every main-table number to the results exports and found no fabricated values and no test-to-training leakage. It found overstated wording, some wrong attributions, and wrong figure labels. All were corrected. No analysis was re-run and no result value changed.

| Change | Where |
|---|---|
| "Identical-recipe cells" renamed "matched cells"; matched attributes (study, curd technology, starter) and unmatched ones (milk species, cheese part) stated | Abstract, 2.4, 3.3, 3.6, 4.1, 4.3, Conclusions, S3 |
| Direction agreement now 9 of 12 against the current mixed cohort (was 10 of 12 against the pre-audit cohort); S3C gains a current-cohort column | 3.3, S3C |
| Within-cell prevalence shifts weighted by 1,868 product pairs (not 2,901 sample pairs); GardonH_2025 supplies 83.9% | Fig. 5C, captions, 4.1, S3B/S3C |
| Fig. 5B colors show coefficient sign, not enrichment | Fig. 5B, caption |
| *Thermus thermophilus*: 48 pasteurized vs. 19 raw detections, 10 from the pink-defect cohort | 3.6, 4.3, S4 |
| I² and HKSJ p describe the stacking-minus-recipe gain, not CLR | Abstract, 3.2, 4.2, Conclusions, Highlights |
| Pooled-null inflation attributed to between-study comparisons | Abstract, 3.3, 4.1 |
| BioSample checks limited to four cohorts (238 profiles); repeated SantAnnaMF_2025 BioSample disclosed | Abstract, 1.3, 2.1, Limitations |
| Actual CV fold counts; fallback stacker rows flagged | 2.2, S1, S5, T2 note |
| UNINA-to-others recipe baselines 0.500–0.697; missing-starter "inflation" claim removed | 3.2, 4.2 |
| Conformal: infinite threshold in 1 of 5 splits at α = 0.10; coverage per profile; under-covered class depends on the shift | 2.5, 3.5, 4.4, Supplementary §3 |
| Technology and core/rind strata dominated by single studies | 3.2, 4.3 |
| SHAP defined as mean absolute value; tree-ensemble parity wording; study-centered control is batch-dependent; inner-tuning fallback as coded | 2.2, 2.6, 3.4, S1, Supplementary §3 |
| Fig. 7 legend generated from the plotted labs; Fig. 6 caption lists the two added taxa; Fig. S1 flow 790 + 164 = 954 − 52 = 902 | Figs. 6, 7, S1 |
| New `scripts/check_tables_vs_results.py`: Tables 1–3 match the results exports (46/46 rows) and the LaTeX tables match the Markdown | scripts |

## Concision and clarity edits (2026-12-17)

Edits after independent concision reviews. No analysis was re-run. Two values from existing result exports are now reported in the text: the recipe-only permutation result and the learned-stacking LOSO p-value.

| Change | Where |
|---|---|
| Abstract adds the complete-metadata matched-cell result (0.623, p = 0.142) beside the 14-cell result (0.716, p = 0.002) | Abstract |
| Missing-starter sensitivity (Δ = +0.164 vs. +0.160) reported in Results; the Discussion points to it | 3.2, 4.2 |
| LOSO p-values for learned stacking (0.0166) and mixed-only stacking (0.0040) both named | 3.2 |
| Recipe-only permutation result reported (0.7566 vs. null 0.5041 ± 0.0506, p = 0.0050) | 3.3 |
| Matched-cell taxon results moved from 3.3 to 3.6, so figures are first cited in order | 3.3, 3.6 |
| Per-study fold counts moved to Supplementary Table S1 | 2.2, S1 |
| Section 3.7, the thermal/ALP paragraph and the Conclusions shortened; every caveat number kept | 3.7, 4.3, 5 |
| Archival Set Transformer sentence removed from the Discussion (still disclosed in 2.3 and Supplementary Methods §2) | 4.2 |
| Species-richness explanation hedged; incorrect majority-class explanation of conformal miscoverage removed; product-unit averaging method stated | 4.3, 4.4, 4.5 |
| Table 1 headers set on two lines to fit the text width; Fig. 6 no longer tags *Thermus thermophilus* as a defect taxon | Table 1, Fig. 6 |
| Audit stale-number check matches whole numbers only | scripts/audit_v7.py |

## Second trim, relevance review and verification fixes (2026-12-18)

Edits after a second trim pass, a review of what each part contributes, and two independent checks of every change since the previous push. No analysis was re-run; added values come from the existing result exports. The audit prose count is now 8,366 words (tables 992), and the reference list has 84 entries (was 83).

### Trimming (second pass and captions)

| Change | Where |
|---|---|
| Filler words and repeated clauses cut; sentences that repeated a table or figure now cite it (empty-set rates in Table 3, guild totals in Fig. 5A, subset LGO detail in Table S1) | 1.2, 2.1, 2.2, 3.1, 3.4–3.6, 4.1, 4.2, 4.5 |
| Audit outcome moved from the aims to Methods | 1.3, 2.1 |
| Second p-value list labeled "stack vs. recipe" | 3.2 |
| Figure captions shortened (545 → 477 words); Fig. 4 explains the "UNINA→others all" point (529 non-UNINA targets, Table S6); Fig. 5A defines kit-risk | Figs. 1–7 |
| PDO-probe split (103 raw- and 97 pasteurized-declared) moved from the Table 1 notes to Methods; "(N = 902)" dropped from the Table 2 and 3 titles | 2.1, Tables 1–3 |

### Relevance review

| Change | Where |
|---|---|
| Archival Set Transformer removed (Methods sentence, Supplementary Methods section, Sagawa et al. reference); Supplementary Methods §3 is now §2 | 2.3, Supplementary Methods, S2 |
| Presence/absence stacking results reported (7 rows; 18-lab LGO 0.7978, Δ +0.0520, p = 0.2909) | 2.3, Table S5 |
| Unweighted within-study AUROC and product-unit averaging defined; product-unit result reported (CLR 0.753 vs. 0.748; stacking 0.826 vs. 0.829) | 2.4, 3.4, 4.5 |
| LOSO caveat: holding out one UNINA dataset leaves the other four in training | 3.2 |
| Values cut in the second trim restored: random-forest and LightGBM pooled AUROCs (0.8147, 0.8164); milk treatment explains 3.1% and 4.2% of the first two components | 3.4, 3.7 |
| Selected-starter sentence corrected: *pasta filata* cheeses were all raw (n = 22) | 3.1 |
| Fig. 7 cited from the Discussion | 4.1 |
| Local file path and the unexpanded-version (`v4`) column removed from the supplement | S3, S3C |

### Verification fixes (46 edits)

| Change | Where |
|---|---|
| ALP-reactivation caveat restored (Chávarri et al., 1998) | 1.1 |
| ISO 11816-1:2013 added to the references | 1.1, References |
| Complete-metadata stacking corrected 0.772 → 0.771 (export 0.7715) | 3.1 |
| Fusion: four logit-level combiners plus one feature-level model (was "five combiners integrated logits") | 2.3, S1 |
| NumPy "higher" rule adds one calibration rank only when the target rank is below the class size; conformal seeds stated (42–46; 142–146 for the within-UNINA calibration split) | 2.5, 2.6, 4.5 |
| Permutations shuffle labels among product units within each study | 3.3 |
| Inner CV uses up to 3 folds; laboratory grouping for held-out splits, product key for k-fold CV | 2.3, Supplementary Methods §2 |
| Replicate claim limited to replicates sharing a product key | 2.2 |
| Kit-risk flags described as possible reagent contaminants, *Thermus* exempt | 3.6, Fig. 5A |
| *L. paracasei* described by size (+0.404, second-largest matched shift), not consistency | 4.3, 5 |
| Pointers fixed: 8-cell test to Tables S3A–B; stacking technology rows to Table T3; sensitivity values to Tables S5 and T2 | 3.1, 3.2, 3.3, 3.5 |
| Figure labels defined: (starter) and [starter] tags, Fig. 6 proportions and dashes, *S. raffinosi* missing from Fig. 5C, Fig. 4B scope | Figs. 4–6 |
| *T. thermophilus* has zero net weighted difference (1/2 cells); *S. raffinosi* is absent from all 14 cells | 3.6, S3C |
| Unnamed-key breakdown corrected: 198 single-class (including 4 in YangC_2021) and 9 in WalshAM_2020 | Supplementary Methods |
| Table S1 lists presence/absence stacking; Tables S1 and S5 define complete metadata and the asterisk scope | S1, S5 |
| T1 accession separator, S3B cell labels, LaTeX section links and quotes, and packaged-supplement paths fixed | tables, LaTeX package |
| `verify_latex_package.py` expects 84 references | scripts |

Checks after these edits: audit 0 failures; LaTeX package checks pass; Tables 1–3 match the result exports (0 mismatches).
