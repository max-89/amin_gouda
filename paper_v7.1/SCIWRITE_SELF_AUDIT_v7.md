# `sci-write` & `v5` Parity Self-Audit Report — `PAPER_v7_REWRITE`

**Target:** *International Journal of Food Microbiology* (Abstract `≤ 250` words; Highlights `≤ 85` chars/bullet; unrestricted body length per author instruction; verified strictly against `H:\Amin_gouda\results_v5\`)

## 1. Automated Pass/Fail Gate

| Check | Status | Measured Value |
|---|---|---|
| Abstract <= 250 words | **PASS** | 245 words |
| Word budget informational (unrestricted per user) | **PASS** | 8391 words (prose 7399 + tables 992) |
| All 5 Highlights <= 85 chars | **PASS** | count=5, max 84 chars |
| 100% 1-to-1 Citations (0 uncited, 0 missing) | **PASS** | 83 refs, uncited=[], missing=[] |
| Sentence rhythm (every section mean <= 26.5w, max <= 42w) | **PASS** | violations=0 () |
| Zero markdown backticks in prose & zero <code> tags | **PASS** | backticks=[], code_tags=0 |
| All 5 v5 PNG figures present (and F3 replaced) | **PASS** | F1-F5 present, old F3 removed |
| T1 22-study CSV present (old 20-study removed) | **PASS** | T1_strict_22study_cohort.csv present |
| v5 Cohort & LGO core parity (902, 22, 18, 6,811, 0.7483) | **PASS** | CLR LGO=0.7483 |
| v5 Primary Holm parity (0.8290 vs 0.7458; Holm 0.1272 & 0.0012) | **PASS** | LGO ph=0.1272, U->O ph=0.0012 |
| v5 HKSJ RE_LGO_MixedLabs (I2 80.6%, p_hksj 0.0719) & LOSO 0.8400 | **PASS** | I2=80.6%, p=0.0719 |
| v5 Study-centered CLR (0.6346 ws, 0.4920 pooled) | **PASS** | ws=0.6346, pool=0.4920 |
| v5 Side A parity (0.5922, 0.0010, 0.7163, 0.0020, 2,901, 10 of 12) | **PASS** | null=0.5922, cell=0.7163, pairs=2901 |
| v5 Conformal 36 configs & PDO probe (18 of 19 abstain, 34 past called raw) | **PASS** | abstain=18/19, past_raw=34 |
| v5 E. faecalis (35.5%, 8/10) & all 6 guild SHAP sums | **PASS** | E.faecalis=35.5% (8/10), guilds=6/6 |
| Zero stale v4 main metrics leaked & zero guarded Latin phrase | **PASS** | stale=[], latin_ok=True |
| Zero US/UK spelling drift | **PASS** | all US spelling |
| Zero Banana Rule & code identifier drift | **PASS** | clean canonical prose |
| Fig. 2A uses HKSJ CI & p_hksj (not Wald) | **PASS** | verified in script & PNG |

## 2. Word Budget Breakdown (`v5` Upgraded Manuscript)

| Component | Words |
|---|---:|
| **Abstract (whitespace)** | **245** |
| **Body prose only** | **7399** |
| **Body tables only** | **992** |
| **Body TOTAL (excl. Refs)** | **8391** |
| **References** | **3179 (83 refs)** |

### Section Breakdown

| Section | Prose | Tables | Total |
|---|---:|---:|---:|
| # Raw-milk cheese authentication from shotgun metagenomes: a cross-laboratory benchmark against declared cheese-making data | 54 | 0 | 54 |
| ## Abstract | 282 | 0 | 282 |
| ## 1. Introduction | 950 | 0 | 950 |
| ## 2. Materials and methods | 1861 | 379 | 2240 |
| ## 3. Results | 2603 | 613 | 3216 |
| ## 4. Discussion | 1310 | 0 | 1310 |
| ## 5. Conclusions | 221 | 0 | 221 |
| ## Author disclosures and statements | 118 | 0 | 118 |

## 3. Sentence Rhythm Audit

| Section | Sentences | Mean (words) | Median (words) | Min | Max |
|---|---:|---:|---:|---:|---:|
| Intro | 38 | 24.1 | 23.5 | 8 | 42 |
| Methods | 73 | 21.8 | 21.0 | 7 | 41 |
| Results | 78 | 24.8 | 25.0 | 8 | 42 |
| Discussion | 51 | 24.0 | 24.0 | 4 | 40 |
| Conclusions | 9 | 22.2 | 21.0 | 12 | 32 |

## 4. Highlights Character Count

- `[82/85]` **PASS** — 902 cheese metagenomes from 22 studies were tested across 18 lab groups (7 mixed).
- `[82/85]` **PASS** — Metagenomes beat recipe-matched nulls (0.737 vs. 0.592) and complete-metadata LGO.
- `[78/85]` **PASS** — Added mixed labs kept stacking positive across all 18 folds (0.829 vs. 0.746).
- `[79/85]` **PASS** — Cross-lab heterogeneity stayed high (I² = 80.6%), with 3 of 7 unseen labs weak.
- `[84/85]` **PASS** — Conformal coverage broke across shifts and called 34/78 pasteurized PDO cheeses raw.

## 5. Remaining Author-Supplied Items (`[AUTHORS: ...]`)

- `[AUTHORS: insert]`
- `[AUTHORS: insert package versions]`
- `[AUTHORS: insert grant statement or 'No specific grant received.']`
- `[AUTHORS: declare AI tools and purpose, with full author responsibility.]`
- `[AUTHORS: insert or delete.]`
- `[AUTHORS: add tagged Zenodo release DOI]`
