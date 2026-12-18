# Handoff: overnight fact-check of the IJFM paper (18–19 Dec 2026)

Branch `claude/paper-v7.3-factcheck` (not merged into `main`). The same files are in the zip `handoff/paper_v7.3_factcheck_handoff.zip`.

**Start here:**
- `paper_v7.3/IJFM_Full_Manuscript_v7.3.pdf`: same Markdown render as v7.2, 23 pages.
- `paper_v7.3/IJFM_Manuscript_LaTeX_v7.3.pdf`: the LaTeX submission package, 24 pages; Overleaf may paginate slightly differently.
- `paper_v7.3/IJFM_SUBMISSION_LATEX/Supplementary_Material_IJFM.pdf`: 9 pages, now including Table S7.
- This file.

## 1. What was done

1. **Nine fact-check reports** in `factcheck_v7.3/`:
   - **A–D:** text, section by section.
   - **E, E2:** references and whether each source supports its sentence.
   - **F:** figures, tables and supplement.
   - **G:** data, labels and metadata columns, against the cFMD source files.
   - **H:** lab provenance, duplicates and taxonomy.

   I re-verified each finding before applying it, against the result files, the cFMD source, NCBI/ENA records or the cited paper. Three agent claims were wrong and were not used:
   - "Taleggio a pasta cruda" means uncooked curd, not raw milk.
   - One proposed Dudek et al. author list was wrong.
   - A rounding: UNINA_SM_2025 CLR is 0.879, not 0.880.
2. **The analysis was rebuilt from the public cFMD v1.3.2 Zenodo archive.** The archive works directly as `data/cFMD_v1.3.2.zip`.
   - Seven columns of results: the published run plus runs A–F.
   - Everything is in `reruns_v7.3/`, with exact commands in its README.
3. **Paper v7.3** (`paper_v7.3/`): 99 verified changes, applied together to the tex, the Markdown, the supplement, the data files T1/T4 and the Highlights (md and docx).
   - Change list: `paper_v7.3/CHANGELOG_v7.2_to_v7.3.md`. Exact before/after text: `factcheck_v7.3/edit_log.jsonl`.
   - **The primary numbers are still the published v5 run** (18 groups, N = 902).
   - The new analyses appear only as a robustness paragraph (end of Results 3.4), a Limitations item and Supplementary Table S7.
   - Words: 7,825 by texcount (abstract + body + captions), against 7,119 for v7.2.

## 2. Reproduction: the published results are real

Rebuilt with the original code (run A):
- **Exact matches:**
  - The cohort: N = 902, 656 raw / 246 pasteurized, 552 product keys, 22 studies, 2,822 SGBs, with identical exclusions and overrides.
  - Five of the six Holm contrasts.
  - Both permutation nulls, including the recipe-matched null (0.737 vs 0.592, p = 0.001).
  - The 14 matched cells (0.716) and 8 complete-metadata cells (0.623).
  - The optional-treatment probe (34/78) and the SHAP rankings.
- **Small drift with current library versions:**
  - LGO nested-tuned CLR: 0.751 vs 0.748. A different C wins an inner-CV tie in 3 of 18 folds, which moves LGO stacking to 0.828 vs 0.829 and its Holm p to 0.134 vs 0.127.
  - Random forest and gradient boosting.
  - The GardonH recipe baseline: 0.665 vs 0.644.
  - The 9-pair *pasta filata* stratum.
- **Your action:** if the Colab notebook still exists, run `pip freeze` there and fill `[AUTHORS: insert package versions]`.

## 3. Decisions for you (most important first)

### 3.1 Laboratory grouping

The paper merges the five UNINA datasets "so facility signatures could not leak into test folds", but keeps these separate:
- **Teagasc:** WalshAM, BertuzziAS, QuigleyL and LeechJ (Cotter group; ENA submitter Teagasc).
- **University of Parma:** MilaniC and FontanaF (same lab; 9 shared authors).
- **Dutton:** WolfeBE and SaakC (same PI, but different institutions and kits).
- **MASTER_WP4_TEAGASC_1:** extracted at Teagasc, but sequenced at Trento with the UNINA/MASTER kit and platform.

No duplicate samples cross lab groups; this was checked by run, BioSample, MD5 and profile similarity.

### 3.2 Source-record errors (all verified)

1. **Rind/core of one cheese under different product keys**, so they could cross CV folds:
   - UNINA_SM_2025: 2 pecorinos (libraries Mauriello_C4/C5 and D1/D2).
   - WalshAM: 4 cheeses.
   - LeechJ: 1 wagashi.
   - Keying each pecorino wheel together drops the **confirmatory** UNINA_SM_2025 CLR from 0.879 to 0.780, and the stacking gain from +0.057 to +0.033.
2. **Six BertuzziAS_2018 profiles are commercial smear-culture mixes, not cheese** (ERS2032125–30; ENA titles D1–D3, S1–S3). The paper's own PfeferT rule excludes them, giving N = 896.
3. **Nine cFMD milk-species codes contradict product names:**
   - Buffalo mozzarella ×2 and Pecorino ×4 coded Cow.
   - Wolfe's goat tomme coded Cow.
   - Two probe rows swapped.
4. **CM_UNINA_FFOOD rows look misaligned in cFMD** (e.g., Pecorino Toscano coded *pasta filata*). Two raw-milk-only PDOs (Grana Padano, Fontina) are declared pasteurized, and both got raw calls.
   - Not corrected, because the true values are unknown.
   - **Action:** ask the cFMD curators.
5. **SantAnnaMF** (text fixed in v7.3): SRR30729963 is cheese W (library WCS2) linked to cheese C's BioSample. The 32 profiles are 16 samples × 2 DNA extraction protocols.
6. **cFMD's own depth flag** (`filtered = yes`): 19 cohort profiles. Dropping them moves LGO AUROCs by ≤ 0.005; disclosed in v7.3.

### 3.3 What the corrected analyses show (Supplementary Table S7)

| | Published | E: corrected data, 18 groups | **F: corrected data + provenance grouping (12)** | D: UNINA+Teagasc block (11) |
|---|---|---|---|---|
| CLR vs recipe-matched null | 0.737 vs 0.592 (p = 0.001) | 0.739 vs 0.593 (0.001) | **0.741 vs 0.593 (0.001)** | 0.723 vs 0.586 (0.002) |
| LGO stacking − recipe (Holm p) | +0.083 (0.127) | +0.084 (0.112) | **+0.092 (0.038)** | +0.054 (0.601) |
| UNINA → other labs (Holm p) | 0.696 → 0.856 (0.001) | 0.622 → 0.815 (0.004) | **0.611 → 0.788 (0.017)** | 0.618 → 0.743 (0.207) |
| Random-effects gain (HKSJ p; I²) | +0.124 (0.072; 81%) | +0.116 (0.064; 75%) | **+0.119 (0.037; 53%)** | +0.130 (0.081; 84%) |
| Complete-metadata LGO, CLR vs recipe | 0.773 vs 0.604 | 0.773 vs 0.604 | **0.764 vs 0.667** | 0.792 vs 0.688 |
| UNINA_SM_2025 stacking gain (Holm p) | +0.057 (0.117) | +0.033 (0.296) | +0.033 (0.296) | +0.057 (0.140) |

**What holds everywhere:** CLR beats the recipe-matched null within studies (p ≤ 0.002 in all seven runs), and so do the 14 matched cells.

**What changes with F:**
- The stacking gain over recipes becomes Holm-significant. **This contradicts the Abstract's "did not survive Holm adjustment".**
- The random-effects mean becomes significant, and heterogeneity falls.
- UNINA → other-lab transfer stays significant, but at lower absolute AUROCs.
- The UNINA_SM_2025 confirmatory gain shrinks and is no longer significant.

**What D shows:** merging all Teagasc with UNINA makes WalshAM part of the training side and removes the transfer result's significance.

**Recommendation (v8):**
- Make F the primary analysis: corrected data + provenance grouping C.
- Report the published 18-group run and D as sensitivities.
- Rewrite the Abstract, Results 3.2–3.5, Table 2, the Fig. 2–5 numbers, the Discussion and the Highlights from `reruns_v7.3/runF`.
- Regenerate the figures with your figure scripts. F6, F7 and FS1 are not in the repo.

This is a substantial rewrite, so I did not do it without your go-ahead.

### 3.4 Only you can do

- **Placeholders:** fill all `[AUTHORS: ...]` items: corresponding email, package versions, funding, AI declaration, acknowledgements, and the Zenodo DOI of a tagged code release.
  - For the AI declaration, Elsevier asks for the tool names and their purpose. If AI tools also wrote analysis code, say so in Methods.
- **License:** add one to the repo; it currently has none.
- **Figures:** cosmetic label fixes (report F, item 7), such as study codes in Fig. 6 and 7A and the truncated bar baselines in Fig. 1C/3.
- **Optional:** normalize kit/platform spellings for the sequencing-protocol benchmark. There are four PowerFood variants, plus "Illumina MiSeq" vs "Illumina_MiSeq" and others.

## 4. Main v7.3 text changes (the full list is in the CHANGELOG)

- **Numbers:**
  - Tier 1B n (315/325, not 529); 1.3% (1 of 80); Python 3.13; "3 product keys each".
  - *Thermus*: 42 of 48 pasteurized detections are from two Teagasc studies, so it is more likely a lab marker.
  - *S. raffinosi*: 9 profiles from one study, all *S. thermophilus*-dominated, so cross-assignment is likely.
- **Methods:**
  - The Salter flag: 11 genera, and *Thermus* is not on Salter's list (new Supplementary Methods §3).
  - Product-key wording; the rind/core caveat; the optional-treatment probe defined ("Facoltative", mostly PDO); the SantAnnaMF design; the cFMD depth flag.
  - The shared-institution note.
- **Citations (claim-level):**
  - ISO 11816-1:2024 as the method, with the 350 mU/L legal limit via EFSA 2021.
  - Romano 2025 and Mohamed 2023 removed where unsupported.
  - 11 sentences re-attributed.
  - Dudek 2024 updated to its journal version.
- **Overclaims softened:**
  - Tree-ensemble parity; starter masking.
  - The source of the gain (mostly FalardeauJ, whose recipe baseline is fixed at 0.500).
  - The semi-cooked "thermal bottleneck"; "metagenomics fails on heated cheeses".
  - The Conclusions' coverage and starter claims; the probe's 34/78 framing, including the Grana Padano/Fontina label errors.
- **Data files:**
  - T1 accessions recomputed from per-sample metadata. TEAGASC_1 sits under PRJEB70611 with no public reads; cFMD's "PRGEB63604" corrects to an unrelated project.
  - SGB IDs added to T4.
  - "Supplementary Data T1–T4" naming; supplement sections reordered.

## 5. Continue on your laptop

```
git fetch origin claude/paper-v7.3-factcheck
git checkout claude/paper-v7.3-factcheck
```

Reruns: `reruns_v7.3/README.md`. To start v8, tell Claude: "make v8 from run F" (or the mapping you prefer).
