# PAPER_v6: final version (2026-11-28)

## The paper
| File | What |
|---|---|
| `IJFM_Full_Manuscript_v6_FINAL.pdf` | Final paper, 29 pages, 5 figures |
| `MANUSCRIPT_IJFM_v6_FINAL.md` | Final text (sciwrite pass + all verified fixes) |
| `HIGHLIGHTS_IJFM_v6.md` | 5 highlights |
| `DECISIONS.md` | Every decision and the evidence behind it |
| `CHANGE_LEDGER_v4.md` | Every edit with its reason |
| `*_before_sciwrite.*` | Same paper before the wording pass (same numbers and citations) |

## Results behind the numbers
| Folder | What |
|---|---|
| `results/` | Final results: `run_phase1_v4.py` on Colab, `VERDICT PASS units=22/22`, plus the unchanged Phase 2 (deep model) files and `colab_run_v4.log` |
| `results_sensitivity_nc190/` | Same run with the looser non-cooked filter (n = 190), `VERDICT PASS units=22/22`; not used in the paper |
| `figures/`, `tables/` | Built from `results/` by `scripts/generate_paper_figures_v6.py` |
| `scripts/` | `run_phase1_v4.py`, `run_phase2_v3.py`, `generate_paper_figures_v6.py` |
| `review/` | Fable and Codex reviews, verified findings, sciwrite report, pre-registered plan |

## Not in the paper (side analyses)
`H:\Amin_gouda\side_analyses\`: recipe-matched contrast, paired keys, source tracking (`results_side_v1/`, `SIDE_RESULTS.md`) and the heat-tolerance literature check (`HEAT_TOLERANCE_TABLE.md`).

## Still open (author side)
- Length: about 10,700 words of text vs the IJFM limit of 8,000; Abstract about 300 words vs 250; highlight 1 is 86 characters vs 85.
- 11 `[AUTHORS: ...]` placeholders; Supplementary Table S1 label audit; Zenodo DOI; package versions.
