# Handoff: paper v8 (19 Dec 2026)

**Start here:**
- `IJFM_Manuscript_LaTeX_v8.pdf`: the LaTeX submission build, 25 pages.
- `IJFM_Full_Manuscript_v8.pdf`: the Markdown render, 23 pages.
- `IJFM_SUBMISSION_LATEX/Supplementary_Material_IJFM.pdf`: 9 pages.
- `CHANGELOG_v7.3_to_v8.md`: every change, with old → new results.

Branch: `claude/paper-v7.3-factcheck`. The v7.3 material (`paper_v7.3/`, `factcheck_v7.3/`) is unchanged.

## 1. What v8 is

v8 makes the corrected-record, provenance-grouped analysis (`reruns_v7.3/runF`) the primary analysis.

**Cohort:** N = 896 (656 raw / 240 pasteurized), 541 product keys.

**Laboratory groups:** 12 groups, 6 of them mixed:
- **UNINA:** the five UNINA datasets plus MASTER_WP4_TEAGASC_1, which shares their MASTER extraction kit and platform.
- **Teagasc:** WalshAM, BertuzziAS, QuigleyL, LeechJ.
- **Parma:** MilaniC, FontanaF.
- **Dutton:** WolfeBE, SaakC.
- All other studies are their own groups.

**Source-record corrections:**
- Six BertuzziAS commercial culture mixes are excluded.
- Rind and core of seven cheeses are keyed together.
- Nine milk-species codes are corrected from product names.
- SRR30729963 is keyed to cheese W.

Every number in the text, tables, figures and supplement comes from run F. An independent check recomputed them all from the run outputs. It found three rounding slips and one ambiguous sentence, all now fixed (see the CHANGELOG).

**Sensitivity runs (all with corrected records):**
- E: 18 groups.
- G: UNINA + Teagasc block, 11 groups.
- H: MASTER_WP4_TEAGASC_1 with Teagasc.

These, plus the rebuilt published analysis, are in Supplementary Table S7.

## 2. How the conclusions changed

**Stronger:**
- The LGO stacking gain over recipes now survives Holm adjustment: +0.092, p = 0.038.
- The random-effects mean gain across held-out laboratories is significant: +0.119, HKSJ p = 0.037.
- Between-laboratory heterogeneity (I²) falls from 80.6% (7 laboratories) to 53.5% (6).

**Caveat, stated in the Abstract, Results 3.4, Discussion 4.2, Limitations and Conclusions:** that significance depends on the grouping.

| Grouping (corrected records) | Holm p for the LGO stacking gain |
|---|---|
| 12 groups, primary | 0.038 |
| 12 groups, TEAGASC_1 with Teagasc | 0.029 |
| 18 groups | 0.112 |
| 11-group UNINA + Teagasc block | 0.521 |

**Unchanged:**
- CLR beats the recipe-matched null in every variant: 0.741 vs 0.593 in v8, p = 0.001.
- The 8 complete-metadata cells are still not significant: 0.618, p = 0.142.
- Conformal coverage still breaks under shift.
- 34 of 78 pasteurized-declared probe cheeses are still called raw.

**Weaker:**
- The UNINA_SM_2025 confirmatory gain: Holm p = 0.296.
- 22-study LOSO stacking: p = 0.055.
- UNINA → others transfer stays significant (Holm p = 0.017), but at lower AUROCs (0.611 → 0.788), and its recipe baselines depend on the composition of the UNINA training set.

## 3. Decisions for you

1. **Framing (decided 19 Dec 2026: keep the 12-group provenance grouping as primary).** The paper claims a Holm-significant stacking gain only under the two provenance-based groupings. It reports the groupings where the gain fails (18 groups; the 11-group UNINA + Teagasc block) in Results 3.4 and Supplementary Table S7.
2. **Laboratory-group names.** The text uses "UNINA", "Teagasc", "Parma" and "Dutton" (Rachel J. Dutton is the corresponding PI of both WolfeBE_2014 and SaakC_2023). Rename them if you prefer neutral labels.
3. **Figures 6, 7 and S1 are re-drawn**, because the original scripts were not in the repository. Their layout follows the originals, with Liberation Sans instead of Arial.
   - If you still have the original scripts, you can regenerate these three figures from `reruns_v7.3/runF` and the cohort dump. Commands are in `scripts/README_v8_figures.md`.
4. **Word count:** 8,007 by texcount (abstract + body + captions), against 7,825 for v7.3. The abstract is 247 words by texcount (v7.3: 244).

## 4. Still only you can do

- **`[AUTHORS: ...]` placeholders:** corresponding email, funding, AI declaration, acknowledgements, and the Zenodo DOI of a tagged code release. Package versions are now filled in.
- **License:** add one to the repository.
- **cFMD curators:** report the CM_UNINA_FFOOD rows that look misaligned (e.g., Pecorino Toscano coded *pasta filata*). Two raw-milk-only PDOs (Grana Padano, Fontina) are declared pasteurized, and both got raw calls. v8 leaves these uncorrected, because the true values are unknown.
- **Figure cosmetics** (still open from the v7.3 fact-check, report F items 7–8):
  - Fig. 6 and 7A use abbreviated study labels (e.g., "CM_FFOOD", "GardonH'25"). Either use the exact codes (the `ABBR` dict in `scripts/make_f6.py`, `short()` in `scripts/make_f7.py`) or add "Study labels are abbreviated; full codes in Table 1" to the captions.
  - The bars in Fig. 1C and 3A–C start from a truncated baseline. Start them at 0 or 0.5 (chance), or switch to dot plots (`scripts/rebuild_f1_f5_190mm.py`).

## 5. Continue on your computer

```
git fetch origin claude/paper-v7.3-factcheck
git checkout claude/paper-v7.3-factcheck
```

The handoff zip (`handoff/paper_v8_handoff.zip`, sent separately) adds the out-of-fold predictions and the cohort dumps that are not in the repository.
