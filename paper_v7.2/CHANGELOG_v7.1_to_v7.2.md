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
