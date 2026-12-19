# Changes from v7.3 to v8

## Why

v8 makes run F of the v7.3 fact-check the primary analysis: corrected source records plus laboratory groups defined by data provenance. This was the v7.3 handoff recommendation, and the authors approved it.

Every number now comes from `reruns_v7.3/runF`:
- the text;
- Tables 1–3, Figs 1–7 and Fig. S1;
- Supplementary Tables S1 and S3–S7, and Data T1–T4.

Two new runs with corrected records complete the grouping comparison:
- `runG`: UNINA and Teagasc in one block (11 groups).
- `runH`: MASTER_WP4_TEAGASC_1 grouped with Teagasc.

## Cohort and design

| | v7.3 (published analysis) | v8 |
|---|---|---|
| Profiles (raw / past.) | 902 (656 / 246) | 896 (656 / 240) |
| Product keys (sample-ID fallbacks) | 552 (207) | 541 (192) |
| Laboratory groups (mixed) | 18 (7) | 12 (6) |
| UNINA group | 5 datasets, n = 373 | + MASTER_WP4_TEAGASC_1 (same MASTER kit and platform), n = 381 |
| Other merged groups | none | Teagasc (WalshAM, BertuzziAS, QuigleyL, LeechJ); Parma (MilaniC, FontanaF); Dutton (WolfeBE, SaakC) |

- **Excluded:** six BertuzziAS_2018 profiles (ERS2032125–30). They are commercial smear-culture mixes, not cheese, so the PfeferT rule applies to them.
- **Corrected:**
  - Rind and core of seven cheeses now share one product key: two UNINA_SM_2025 pecorino wheels, four WalshAM_2020 cheeses and one LeechJ_2020 wagashi.
  - Nine milk-species codes were changed to match the product names.
  - SRR30729963 is now keyed to cheese W.
- **Package versions:** the results now come from the rebuilt environment, so the versions are stated in Methods 2.6. This removes one `[AUTHORS]` placeholder.

## Key results (published analysis → v8)

| | v7.3 | v8 |
|---|---|---|
| LGO CLR / recipe / stacking (within-study) | 0.748 / 0.746 / 0.829 | 0.746 / 0.757 / 0.849 |
| LGO stacking − recipe (Holm p) | +0.083 (0.127) | +0.092 (**0.038**) |
| UNINA → others (Holm p) | 0.696 → 0.856 (0.001) | 0.611 → 0.788 (0.017) |
| Random-effects gain (HKSJ p; I²) | +0.124 (0.072; 80.6%) | +0.119 (**0.037**; 53.5%) |
| Fixed-C CLR vs recipe-matched null | 0.737 vs 0.592 (p = 0.001) | 0.741 vs 0.593 (p = 0.001) |
| 14 matched cells / 8 complete cells | 0.716 (0.002) / 0.623 (0.142) | 0.718 (0.001) / 0.618 (0.142) |
| Pooled permutation null | 0.682 | 0.631 |
| Complete-metadata LGO, CLR vs recipe | 0.773 vs 0.604 | 0.764 vs 0.667 |
| Weak unseen laboratories (CLR) | 3 of 7 (0.514–0.641) | 2 of 6 (0.595–0.630); SaakC_2023 0.458 inside Dutton |
| Probe: past.-declared called raw | 34/78 | 34/78 |
| UNINA_SM_2025 CLR (confirmatory 1) | 0.879 | 0.780 |

**Grouping sensitivity (Supplementary Table S7).**
- The LGO stacking gain survives Holm adjustment under both 12-group provenance groupings:
  - primary: p = 0.038;
  - TEAGASC_1 with Teagasc: p = 0.029.
- It does not survive with:
  - 18 groups and corrected records: p = 0.112;
  - the 11-group UNINA + Teagasc block: p = 0.521. This grouping also removes the significance of the UNINA → others transfer (Holm p = 0.121).
- The recipe-matched CLR result holds in every variant (p ≤ 0.002).

## Text, by section

- **Abstract and Highlights:**
  - New cohort and groups, and every number updated.
  - The stacking gain is now Holm-significant but grouping-dependent. The Abstract says so, and the third Highlight now reads "only with provenance groups".
- **Introduction:**
  - 1.3: 896 profiles; six unseen mixed laboratories.
- **Methods:**
  - 2.1: culture-mix exclusion, record corrections, provenance-based laboratory groups (n = 381 UNINA), and 192 unnamed keys. The SantAnnaMF fix is applied: each record is keyed by its library.
  - 2.2: tier sizes (Tier 1B n = 381 / 515; 819 without optional thermization; 212 rind); 6 mixed labs.
  - 2.2: the preprocessing paragraph now says rind and core of one cheese share a key; 13 keys are shared across core/rind transfer.
  - 2.4: 12-group LGO; k = 6 laboratories.
  - 2.6: 585 SGBs; 896 samples in the PCA; package versions.
- **Results 3.1:** cohort percentages (1 of 74 when technology unreported) and benchmark numbers. After removing FalardeauJ, CLR and recipes are now close (0.728 vs 0.714), while stacking reaches 0.767.
- **Results 3.2:**
  - Two of six Holm contrasts are now significant: LGO and UNINA → others.
  - Excluding the no-starter targets leaves a larger transfer gain (+0.264).
  - Per-laboratory transfer and random effects are rewritten for six laboratories.
  - 22-study LOSO stacking is no longer significant (p = 0.055). The sentence calling LOSO "less strict" was removed.
- **Results 3.3–3.7:**
  - All numbers updated.
  - The sensitivity paragraph in 3.4 is rewritten around Table S7.
  - 3.5:
    - q₀ is infinite in 2 of 5 within-UNINA splits.
    - Stacking raw-milk coverage under UNINA → others is 0.502.
    - *Pasta filata* CLR pasteurized coverage is 0.733.
    - Probe: 16 of 19 DecadtH abstentions plus 3 pasteurized calls.
  - 3.6: *Thermus* detections are attributed to the Teagasc group.
- **Discussion:**
  - 4.2 is rewritten: the stacking gain is conditional on laboratory grouping. The transfer gain is no longer concentrated in FalardeauJ (+0.185 without it), and recipe baselines depend on the UNINA training set.
  - 4.1, 4.3 and 4.4: numbers updated.
  - Limitations 1, 3 and 5 are updated. Item 5 is now "Laboratory grouping and source records".
- **Conclusions:** rewritten with the v8 numbers and the grouping caveat.
- **Tables:**
  - 1–3 regenerated.
  - Table 2 has six held-out laboratories, including the Dutton and Teagasc groups (Teagasc within-study pairs come from WalshAM_2020).
- **Figure captions:** Figs 1–5 updated (N, 12-group LGO, six laboratories, 515 non-UNINA targets, 585 SGBs).

## Figures

- **F1–F5:** regenerated with the repository script, patched to read the run's own laboratory groups (12-lab labels, Dutton and Teagasc rows).
- **F6, F7 and FS1:** rebuilt with new scripts (`scripts/make_f6.py`, `make_f7.py`, `make_fs1.py`), because the originals are not in the repository.
  - `make_f7.py` reproduces the published PCA numbers exactly on the earlier cohort.
  - The FS1 flowchart now includes the culture-mix exclusion and the record corrections.
- **Fonts:** Liberation Sans, which is metric-compatible with Arial. Arial was not available in the build environment.
- **Presentation fixes** (v7.3 fact-check, report F items 7–8):
  - AUROC bars in Figs 1C and 3A–C now start at 0. The dashed chance line (0.5) is kept, and value labels sit on a white background so the line does not cross them. Fig. 3C no longer shows a 1.1 tick.
  - Study labels in Figs 3C, 6 and 7A use the exact study codes of Table 1, matching Fig. 2 and the Fig. 7A legend. Merged laboratories keep their group names.
  - To fit the longer labels, Fig. 3 is now 184 mm tall (was 176 mm) and Fig. 6 is 203 mm (was 192 mm). Figs 2, 4 and 5 regenerate byte-identically.

## Supplement

- **S1:** tier sizes, 6 mixed labs, and LGO over 8 laboratory groups for complete metadata.
- **Methods §2:**
  - New bullets: "Laboratory groups (primary)" and "Source-record corrections".
  - Updated: unnamed keys, pairs per laboratory, shared keys, within-UNINA conformal splits (55/22/23 realized; 2 of 5 infinite thresholds).
- **FS1 caption:** 58 excluded; N = 896.
- **S3–S6:** regenerated from run F.
  - S4: *Psychrobacter immobilis* enters the top 12 and *Glutamicibacter arilaitensis* leaves.
- **S7:** rebuilt around the primary analysis, with the corrected-record alternatives (TEAGASC_1 with Teagasc, UNINA + Teagasc block, 18 groups), the rebuilt published analysis, and the published Colab values.
- **Data T1–T4:** regenerated.
  - T1 keeps the per-sample accessions and now lists the v8 laboratory groups.
  - T2 has 198 rows.
  - T4 keeps the SGB column.

## Independent verification

A separate check recomputed every number in the text, tables, supplement and highlights from the run F, G, H, E and A outputs. It found three rounding slips and one ambiguous sentence; all are fixed:
- Results 3.1: the 10-study recipe AUROC is 0.745 (was 0.746), and pooled CLR is 0.878 (was 0.879).
- Results 3.5: stacking left 11.0% of uncooked-curd sets empty (was 11.1%).
- Results 3.4: the reproduction sentence now gives separate bounds: within 0.001 for the recipe and stacking AUROCs of the six confirmatory contrasts, and within 0.007 for CLR. The v7.3 wording ("every confirmatory AUROC to within 0.003") did not hold for CLR, which differs by 0.006 for others → UNINA.

## Layout

- Conformal equation (5) is split over two aligned lines. In the v7.3 PDF it ran into the right margin.

## Points that moved against the paper (worth knowing before review)

- The UNINA_SM_2025 confirmatory gain shrinks (+0.033, Holm p = 0.296).
- 22-study LOSO stacking is not significant (p = 0.055).
- Learned stacking under-covers raw milk under UNINA → others conformal shift (0.502).
- Holm significance of the LGO stacking gain depends on how laboratories are grouped.
