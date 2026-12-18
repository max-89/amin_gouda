# Fact-check H: laboratory provenance, duplicate samples, SGB taxonomy (v7.3)

Scope: the 22 strict studies (902 profiles) and the 200 optional-heat-treatment ("Facoltative") probe profiles. Together they are 1,102 profiles. Nothing in the repo was edited except this file.

Sources:
- **cFMD v1.3.2**: cFMD_metadata.tsv, cFMD_datasets.tsv, per-study `*_taxonomic_profiles.tsv` and `*_additional_cheese_metadata.tsv`.
- **ENA portal filereports** for all 23 BioProjects (fields: center_name, instrument, library strategy/source, aliases, read counts, fastq_md5), plus the ENA sample record for ERS17785789.
- **NCBI BioProject pages**: PRJNA1094419, PRJNA997801, PRJNA1206071, PRJNA1299487, PRJNA1233909.
- **Full text**:
  - Quijada et al. 2025, *Nat Microbiol* 10:1854 (PMC12313530): methods and author contributions.
  - De Filippis et al. 2024, *npj Biofilms Microbiomes* 10:67 (PMC11297241): methods and affiliations.
  - Saak et al. 2023 (PMC9948695): methods.
- **Europe PMC affiliations**: Fontana et al. 2023 and Milani et al. 2019.
- **Pipeline outputs**: results_v5/oof/oof_Tier2B_LGO.csv (902 strict), results_v5/phase1_facoltative_v3.csv (200 probe), results_v5/phase1_top_sgbs_v3.csv, paper_v7.3/tables/T1 and T4.

Note on tools: the OpenAlex MCP server offered only `read_reviews` (no search or get_work). A direct OpenAlex API call was blocked by the permission classifier, and the Scite quota was exhausted. Affiliations therefore come from Europe PMC, PMC, BioProject and ENA records, as listed per study below. Where an affiliation rests only on the cFMD reference's author list, the table says so.

Scripts and intermediate tables (read-only, `python -I`) are in `/tmp/claude-0/s/062788710400/scratchpad/audit_H/`. Key outputs:
- `cohort_joined.csv`: 1,102 profiles joined to cFMD metadata.
- `cohort_ena.csv`: the same profiles joined to ENA run metadata.
- `dup_exact_identical_profiles.csv` and `dup_complex_candidates_crosskey.csv`.
- `sgb_clades_by_dataset.csv`.
- `ena/*.tsv`: raw ENA filereports.

---

## 1. Problems (most severe first)

### H-C1 — CRITICAL: the 18 "laboratory groups" are not independent laboratories. Correct to 12 groups and 6 mixed laboratories

**Evidence.** Each line below names the studies that share a laboratory, a wet-lab pipeline, or both.

- **Teagasc (Cotter lab, Moorepark): WalshAM_2020, BertuzziAS_2018, QuigleyL_2016, LeechJ_2020.**
  - ENA `center_name` is "Teagasc Food Research Centre; Ireland; TEAGASC" for all four BioProjects (PRJEB32768, PRJEB15423, PRJEB6952, PRJEB35321). The study titles read "Cotter lab CS study" and "Cotter Lab FF study".
  - The cFMD reference author lists overlap: Cotter, Walsh AM, Kilcawley, Macori, Crispie, O'Sullivan, McSweeney.
  - All four used Teagasc-era kits (PowerFood or PowerSoil) and Teagasc sequencers (NextSeq 500, MiSeq, HiSeq 1500).
- **University of Parma (Laboratory of Probiogenomics plus GenProbio srl): MilaniC_2019, FontanaF_2023.** Europe PMC affiliations for both papers list the Laboratory of Probiogenomics and GenProbio srl, Parma. Shared authors: Milani, Ventura, Turroni, Lugli, Mancabelli, Alessandri, Longhi, Anzalone, Viappiani.
- **Dutton lab: WolfeBE_2014 (Harvard) and SaakC_2023 (UCSD).**
  - Rachel J. Dutton is the corresponding PI of both.
  - The technical pipelines do **not** overlap. Wolfe 2014 used PowerSoil, HiSeq 2000, and MG-RAST deposition. Saak 2023 used phenol-chloroform extraction and sequencing at the UCSD IGM Genomics Center on a NovaSeq 6000 (PMC9948695 methods).
  - Merging them is therefore a conservative PI-level choice. Keep the unmerged version as a sensitivity analysis.
- **MASTER_WP4_TEAGASC_1 belongs technically with the UNINA MASTER datasets, not with the legacy Teagasc datasets.** See H-M1.

**Effect on claims.** Under the proposed mapping (Section 2) the cohort has **12 lab groups and 6 mixed-class laboratories** (UNINA+MASTER, TEAGASC, DUTTON, GardonH, FalardeauJ, SantAnnaMF). The manuscript states:
- "18 laboratory groups" (L47, L98, Table 1 total row);
- "18-group LGO" (L203, L260, S5 and others);
- "seven independent mixed laboratories" (L339);
- "k = 7 held-out mixed laboratories" (L171, L213);
- "6 unseen mixed labs" (L211, L267).

All of these statements are wrong as provenance claims, and every LGO, Tier 1B, conformal, PDO-probe and random-effects number that depends on `lab_group` needs the rerun. Counts of groups and mixed labs under each candidate mapping (my recount from the strict cohort):

| Mapping | Groups | Mixed labs | Largest group |
|---|---|---|---|
| A: current (UNINA only) | 18 | 7 | UNINA 373 |
| B: runB in progress (TEAGASC_1 placed in TEAGASC) | 12 | 6 | UNINA 373; TEAGASC 117 |
| **C: proposed (TEAGASC_1 placed in UNINA+MASTER)** | **12** | **6** | UNINA+MASTER 381; TEAGASC 109 |
| D: connected components (TEAGASC_1 bridges UNINA and Teagasc) | 11 | 5 | UNINA+TEAGASC 490 |

**Exact fix.**
1. Use mapping C as the primary analysis.
2. Report B, D, and "drop TEAGASC_1" as sensitivity analyses. TEAGASC_1 has 8 single-class profiles in 1 product key, so B, C and "drop" should differ little. D removes WalshAM_2020 from the UNINA→others target set, leaving n = 260 instead of 315.
3. After the rerun, update text and tables as follows:
   - L47/L98/Table 1: "22 studies, 12 laboratory groups".
   - Methods L98: replace "Five datasets from the University of Naples Federico II were merged into one UNINA laboratory group (n = 373)" with a sentence listing all four multi-study groups:
     - UNINA plus the MASTER/UNITN-sequenced MASTER_WP4_TEAGASC_1: 6 datasets, n = 381.
     - Teagasc: 4 datasets, n = 109.
     - University of Parma: 2 datasets, n = 130.
     - Dutton laboratory: 2 datasets, n = 40.
     - State the rule: studies sharing a laboratory, an extraction protocol or a sequencing facility were merged.
   - L339 "seven" → "six"; k = 7 → k = 6 in L171, L213 and the `fig:re` caption (L208).
   - L211/L267 "6 unseen mixed labs" → "5 unseen mixed laboratory groups (6 studies)" under C.
   - Table 1 "Lab group" column: replace "---" with TEAGASC, PARMA or DUTTON where applicable.

### H-M1 — MAJOR: where MASTER_WP4_TEAGASC_1 was extracted and sequenced

Bottom line: it was sampled and DNA-extracted by Teagasc using the harmonised MASTER protocol. Libraries were built and sequenced centrally at the University of Trento (UNITN), the same as the UNINA MASTER datasets. The runB merge puts it with the wrong group.

**Evidence.**
1. **cFMD metadata.** `DNA_extraction_kit = QIAGEN_MASTERWP4_kit` and `sequencing_platform = Illumina_NovaSeq_6000`, curated by N. Carlino (UNITN). In the cohort this kit label is shared **only** with DeFilippisF_xxxx, MASTER_WP4_UNINA_1 and MASTER_WP4_UNINA_2. The legacy Teagasc studies use PowerFood or PowerSoil with NextSeq 500, MiSeq or HiSeq 1500.
2. **The 8 strict profiles** (TGS02-27_0…30_0 and TGS05-27_0…30_0, all labelled "Mozzarella", water buffalo, pasteurized):
   - They are ENA BioSamples ERS17785789–ERS17785811 (SAMEA115120946…), registered by "TEAGASC FOOD RESEARCH CENTRE".
   - Their titles read "MASTER_WP4_TEAGASC_1_TGS02-27_0" and the description "Metagenomic sequencing reads from cheese". Collection date 2020-01-29.
   - **No public runs exist.** The ENA read_run filereport for ERS17785789 is empty, and cFMD `run_accession` is blank.
   - These 8 profiles are **not** in PRJNA1094419. They are also not in PRJEB63604, whose 109 runs are TGSxx-01…13 processing-environment samples only.
   - cFMD's project code "PRGEB63604" is a typo for PRJEB63604, and it is wrong for these 8 samples anyway.
3. **The dataset-level shared BioProject is real.** PRJNA1094419 ("Food metagenomes from MASTER EU") was submitted by the **University of Trento**, whose description reads "Food metagenomes sequenced within the MASTER EU initiative". Its 270 runs include:
   - 46 other TEAGASC_1 profiles (Ireland);
   - all 119 DeFilippisF_xxxx profiles (DF_ 69, DS_ 50);
   - 95 MASTER_WP4_UNINA_1, 4 MASTER_WP4_UNINA_2 and 6 MASTER_WP4_CSIC_2 profiles.
   Run aliases use the UNITN `*_R1.fastq.bz2` convention.
4. **Quijada et al. 2025, *Nat Microbiol* (MASTER WP4; Irish cheese facilities deposited in PRJEB63604).**
   - Author contributions: "N.M.Q., V.V., C.B., F.D.F., **R.C.-R.**, N.C., M.D., I.C-T., C.S., S.K. and S.S. performed samples preprocessing and DNA extraction". R. Cabrera-Rubio is at Teagasc; V. Valentino and F. De Filippis are at UNINA.
   - Also: "**F.P. and N.S. sequenced the extracted DNA**". Federica Pinto and Nicola Segata are at the University of Trento.
   - Methods: a modified PowerSoil Pro protocol (the MASTER SOP), Nextera XT v2 libraries, NovaSeq PE150.
   - De Filippis et al. 2024, *npj Biofilms Microbiomes* (MASTER dairy mapping in 73 facilities across AT, IE, IT and ES) describes the same pipeline. It deposits the Irish data in PRJEB63604 and is a linked publication of PRJNA997801, which holds the MASTER_WP4_UNINA_2 profiles.

**Conclusion.** TEAGASC_1 shares with the UNINA MASTER datasets:
- the extraction protocol (MASTER SOP);
- the library chemistry (Nextera XT);
- the sequencing facility (UNITN) and platform (NovaSeq);
- the submission and curation (UNITN, Carlino).

It shares with the legacy Teagasc datasets only the institution that sampled it and extracted its DNA.

**Exact fix.**
- Assign MASTER_WP4_TEAGASC_1 to the UNINA(+MASTER) group (mapping C). Rename the group "UNINA + MASTER/UNITN-sequenced", or keep "UNINA" and say in Methods that it includes this dataset.
- Report runB (Teagasc assignment) and a run without TEAGASC_1 as sensitivity analyses.
- Cite Quijada 2025 and De Filippis 2024 for the MASTER rows of Table 1. Only Carlino 2024 and Dey 2026 are cited now.

### H-M2 — MAJOR: *Thermus thermophilus* SGB17566 reflects a Teagasc laboratory signal, not a heat-treatment signal

**Evidence (strict cohort).**
- **Pasteurized detections: 48.** 42 of them (87.5 %) come from two Teagasc studies:
  - BertuzziAS_2018: 32 of its 42 profiles, at 0.004–0.30 % relative abundance (median 0.065 %). These are pilot-plant cheeses with low-level background.
  - QuigleyL_2016: 10 of 10, at a median of 10.4 % and a maximum of 14.6 % (the pink-defect cheeses).
  - The remaining 6 come from DeFilippisF_xxxx (2) and MASTER_WP4_UNINA_1 (4).
- **Raw detections: 19.** 17 of them (89.5 %) come from UNINA+MASTER.
- The manuscript (L303, Supp. Table S4 note) cites only Quigley's 10 of 48. It also treats *Thermus* as a cheese taxon (L185). Report C found that Salter 2014 Table 1 does not list *Thermus*, so the exemption wording needs fixing anyway (see C). The concentration in one laboratory shown here holds either way.
- The reported "sign consistency 1.0" across 18 LGO folds is an artefact of splitting Teagasc into 5 groups: Bertuzzi or Quigley stays in training in 17 of the 18 folds.

**Quick refit (approximate).** I used the pipeline's CLR (pseudocount 1e-4, min_prev 2, standardised) with LR at C = 0.05, balanced. This is the same recipe but not the pipeline's exact fold objects. The *T. thermophilus* coefficient is:
- −0.31 with BertuzziAS_2018 held out;
- −0.22 with QuigleyL_2016 held out;
- **−0.09 with all four Teagasc studies held out.**

The same refit shrinks *Lactiplantibacillus paraplantarum* SGB7201 (T4 rank 15) from −0.30 to −0.01; 71 % of its pasteurized detections are Teagasc. *Lactobacillus helveticus* has 74 % of its pasteurized detections in Teagasc.

**Exact fix.**
- L303: after "contributed 10 of the 48", add: "and BertuzziAS_2018, also from Teagasc, another 32 (all < 0.3 % abundance); 42 of 48 pasteurized detections, and 17 of 19 raw detections (UNINA), therefore come from one laboratory each, so the coefficient indexes laboratory rather than milk treatment."
- Replace "kept a strong negative LGO coefficient (−0.275 ± 0.200 SD)" with the merged-lab LGO value from the rerun, using its sign consistency.
- Revise the "*Thermus* treated as a cheese taxon" justification (L185, Fig. 5 caption) to mention the lab concentration.
- Re-derive `lgo_sign_consistency` for all T4 taxa under mapping C before quoting it.

### H-M3 — MAJOR (incidental; data columns): CM_UNINA_FFOOD cheese metadata appears row-misaligned in cFMD, which puts some labels in doubt

**Evidence.** In `CM_UNINA_FFOOD_additional_cheese_metadata.tsv`, **19 in-cohort rows (10 strict, 9 probe)** carry attributes that are impossible for the named product (script `ffood_consistency.py`). Adjacent rows look swapped:

| Product name | Attributes given | Why impossible |
|---|---|---|
| FFOOD_224 Water_buffalo_mozzarella | Sheep, Semicooked | buffalo-milk *pasta filata* |
| FFOOD_226 Pecorino_Carmasciano | Water buffalo, Pasta_filata | sheep cheese |
| FFOOD_327 Asiago | Sheep, Facoltative | cow cheese |
| FFOOD_328 Pecorino_Sardo | **Cow, pasteurized ("Yes")** | sheep cheese |
| FFOOD_398 Parmigiano_Reggiano | Sheep, Facoltative, Semicooked, 1–3 months | raw cow milk, cooked curd, long ripening |
| FFOOD_407 Pecorino_Sardo_24_M | Cow, Cooked curd, NWC | sheep cheese |
| FFOOD_317 and FFOOD_310 Grana_Padano_DOP_oltre_24_mesi | Semicooked, 1–3 months, Facoltative | raw-milk cooked-curd PDO |
| FFOOD_321 Pecorino_Toscano | Cow, Pasta_filata | sheep cheese |
| FFOOD_423 Trentingrana_24_M | Pasta_filata | cooked-curd cheese |
| FFOOD_248 and FFOOD_281 Water_buffalo_mozzarella | Cow, raw, Selected | buffalo-milk cheese |

Consequences:
- **FFOOD_328 is one of only 3 pasteurized CM_UNINA_FFOOD profiles** in a mixed study used in Tier 1A and LGO.
- In the PDO probe, FFOOD_317 "Grana Padano DOP >24 months" is declared **Pasteurized**, which the PDO does not allow, and is certified raw. It is counted among the "34 pasteurized-declared PDOs that received a raw-milk call" (L269).
- The cohort-wide count of "row-based technology (6 keys)" (L356) is probably a symptom of the same misalignment. Its exact link to these rows was not checked.
- The BioSample records for PRJNA1206071 carry no milk or heat-treatment attributes, so they cannot settle the question.

**Exact fix.**
- Ask the cFMD curator (H. Dey) or UNINA for the correct row mapping.
- Until then, run a sensitivity analysis that drops the 10 strict rows (FFOOD_248, 281, 321, 323, 328, 329, 337, 341, 407, 423) and the 9 probe rows (FFOOD_224, 226, 249, 289, 310, 317, 322, 327, 398).
- Reword L269 to exclude or annotate impossible declarations.
- Add to Limitations: "CM_UNINA_FFOOD metadata contain product-incompatible attribute combinations, consistent with row misalignment."

### H-m1 — MINOR: the SantAnnaMF_2025 "one BioSample" statement is factually wrong, and one product key is wrong

This contradicts the VERIFIED verdicts in reports A (L91) and D (L356).
- SRR30729946 is library **CCS2** (cheese C, core, month 2). SRR30729963 is library **WCS2** (cheese **W**, core, month 2).
- The submitter attached both runs to BioSample SAMN43831278 (alias raw_milk_C_core_month_2). No BioSample exists for raw_milk_W_core_month_2: the accession sequence SAMN43831289 (WCS1) → SAMN43831291 (WCS3) skips SAMN43831290.
- The two profiles differ (Bray–Curtis 0.865, Jaccard 0.36). WCS2 is closest to the W-cheese cores: BC 0.47 to WCM2 and 0.58 to WCS3, against 0.79–0.88 to the C cores.

So these are two different cheeses, not two runs of one sample. The label (raw) is unchanged.

**Fix.**
- `label_overrides/v5_label_overrides.csv`: set SRR30729963 commercial_name to Alpine_W. Key counts become Alpine_C 12 and Alpine_W 12.
- L91: "SRR30729963 (library WCS2, raw cheese W core, month 2) is linked in SRA to the BioSample of cheese C (SAMN43831278), a submission error; it was assigned to cheese W."
- L356: delete "Two SantAnnaMF_2025 profiles are separate runs of one BioSample, so…". The 902 profiles are still not independent cheeses because of time series and core/rind sampling; keep that point.

### H-m2 — MINOR: errors in the Table 1 / T1 BioProject column, and the "public" wording

| Study | Current entry | Correction |
|---|---|---|
| MASTER_WP4_TEAGASC_1 | "PRGEB63604, PRJNA1094419" | Strict profiles are ENA BioSamples ERS17785789–ERS17785811 with no public reads; neither project contains them. |
| MASTER_WP4_UNINA_2 | "PRJNA897099, PRJNA997801, PRJNA1094419" | All 76 cohort profiles (48 strict, 28 probe) are in PRJNA997801. PRJNA897099 is a vegetable-facility swab project ("swabs and vegetables from facilities"). |
| CM_UNINA_FFOOD | "PRJNA1206071, PRJNA1054326" | All 180 cohort profiles are in PRJNA1206071. PRJNA1054326 is a beef processing chain project with 0 cohort runs. |

Also:
- The Abstract's "902 public cheese metagenomes": 8 have no public reads (TEAGASC_1), and 35 are MG-RAST-only (WolfeBE_2014 and PorcellatoD_2016). Say "902 cFMD cheese profiles" or footnote this.
- The UNINA_SM_2025 PRJNA1233909 runs (13 profiles) are labelled "Illumina HiSeq 4000" in SRA and cFMD. Their run aliases are Novogene NovaSeq flowcells (`…_HJJKLDSX5_…`, `…_H352WDSX5_…`, `…_HTLHHDSX3_…`).
- cFMD_datasets.tsv lists this dataset as `UNINA_CM_2025` (cFMDv1.3.1), while the data folder and metadata call it `UNINA_SM_2025`.

### H-m3 — MINOR: the sequencing-protocol benchmark uses unnormalised kit and platform strings

`make_tech_features` one-hot encodes raw strings with `handle_unknown="ignore"`. Several are spelling variants of one kit or platform:
- PowerFood: "PowerFood", "DNeasy_PowerFood_Microbial_Kit", "Neasy_PowerFood_microbial_kit", "DNeasy_PowerFood_Kit".
- NextSeq 500: "NextSeq_500" vs "NextSeq 500" (SantAnnaMF only).
- NovaSeq 6000: "Illumina_NovaSeq_6000" vs "Illumina NovaSeq 6000" (GardonH only).
- MiSeq: "Illumina_MiSeq" vs "Illumina MiSeq".
- HiSeq X: "Illumina HiSeq X" vs "HiSeq X Ten".

Under LGO, a held-out lab whose platform is spelled uniquely is treated as unseen (all zeros) even when the platform is in training. This affects GardonH, SantAnnaMF and FalardeauJ (kit) and handicaps the comparator.

**Fix.** Map the strings to canonical kit families and platforms before encoding, then rerun `Gauge_Technical`.

### H-m4 — MINOR: taxonomy presentation (detail in Section 4)

1. Two T4 names are ambiguous: *Psychrobacter immobilis* (SGB10459; 3 kept SGBs share the name) and *Pseudomonas helleri* (SGB12098; 2 kept). Add SGB IDs to T4, Supp. Table S4 and the figures, as `rebuild_p1_p2_p4_p5_190mm.py` already does for duplicated names.
2. "Psychrobacter sp FME13" (SGB69382, T4 rank 20) is an unnamed strain-designation taxon. Write "*Psychrobacter* sp. FME13 (SGB69382)" with "sp." in roman type.
3. *Streptococcus raffinosi* SGB8005 is a valid name (LPSN: Nguyen et al. 2024, IJSEM 74:6442). However:
   - all 9 strict detections are in **one study** (MASTER_WP4_UNINA_1, the most deeply sequenced, median 113 M reads);
   - 94 % of SGB8005-positive profiles have *S. thermophilus* SGB8002 above 50 %, against 29 % of strict profiles overall;
   - its abundance is at trace level.

   This suggests a salivarius-group signal (possibly cross-mapping) that rides on *S. thermophilus*. Label it a single-study trace signal in S4 and the L303/L308 text.
4. L303 uses "*L. paracasei*" (*Lacticaseibacillus*) and "*L. delbrueckii*" (*Lactobacillus*) in the same paragraph. Spell out both genera, or use unambiguous abbreviations.
5. The guild rule `"s__Lactobacillus_" → NSLAB` labels host-associated lactobacilli as NSLAB: *L. gallinarum* (rank 58), *L. crispatus* (84), *L. acidophilus*, *L. gasseri*, *L. paragasseri*, *L. amylovorus*. Either reassign them to "Other" or note it. The NSLAB guild SHAP total (2.995) changes slightly.
6. The 5 masked starter SGBs are correct (see 4.1), but the Supplementary Methods give names only. Add the IDs SGB8002, SGB7985, SGB7984, SGB7048 and SGB7020. Note that masking leaves **11 profiles (9 strict) with an all-zero vector** and 44 with at most 1 non-starter SGB, so the masked control carries no information for them.

### H-m5 — MINOR: small data and column notes

- `results_v5/phase1_top_sgbs_v3.csv` column names `mixed_6study_*` hold 10-study values, because `MIXED_STUDIES` is reassigned at runtime (L1628–1634). The T4 rename to `mixed_10study_*` is correct; rename the source columns.
- FontanaF_2023: for 46 of 128 profiles, cFMD `n_of_bases` is more than 1.1× the bases deposited in SRA (up to 4.3×). No MinION run in the same BioSample explains this; cFMD probably used non-public or merged files. No duplication was detected (Section 3). Informational only.
- QuijadaN_2022 is a metatranscriptomics paper. The cohort correctly uses its 2 **DNA** runs (S2-DNA ERR7245779 and S4-DNA ERR7245780: WGS, METAGENOMIC), not the RNA-Seq runs. Verified.

---

## 2. Proposed study → laboratory group mapping (mapping C)

Evidence keys: **ENA** = ENA `center_name`; **BP** = NCBI BioProject submitting organisation; **FT** = full-text or Europe PMC affiliation check; **ref** = author list in the cFMD reference only (affiliation not re-fetched). Kit and platform are from cFMD_metadata.tsv; read lengths match.

| Study | Current group | **Proposed group** | Lab / institution | Extraction (cFMD) | Sequencing | Evidence |
|---|---|---|---|---|---|---|
| CM_UNINA_FFOOD | UNINA | **UNINA+MASTER** | UNINA–UNITN collaboration | missing | NovaSeq 6000 (UNITN, bz2 aliases) | BP PRJNA1206071: Univ. Trento, "Collaboration between UNINA and UNITN for the collection and metagenomic sequencing of food samples" |
| UNINA_SM_2025 | UNINA | **UNINA+MASTER** | UNINA (Magliulo, De Filippis group) | PowerFood | HiSeq X Ten (118); 13 labelled "HiSeq 4000" are Novogene NovaSeq | BP PRJNA1299487 and PRJNA1233909: Univ. Naples Federico II. These BioProjects re-deposit 48 FFOOD, 7 DF and 13 PA/GR libraries of the other UNINA datasets (cFMD excluded them). |
| MASTER_WP4_UNINA_1 | UNINA | **UNINA+MASTER** | UNINA extraction; UNITN sequencing | QIAGEN_MASTERWP4_kit | NovaSeq 6000 | BP PRJNA1094419: Univ. Trento, "sequenced within the MASTER EU initiative"; FT Quijada 2025 contributions |
| MASTER_WP4_UNINA_2 | UNINA | **UNINA+MASTER** | UNINA (MASTER dairy mapping); UNITN sequencing | QIAGEN_MASTERWP4_kit | NovaSeq 6000 | BP PRJNA997801: Universidad de León, MASTER grant 818368, linked to De Filippis 2024, Carlino 2024 and Quijada 2025; UNITN-style aliases |
| DeFilippisF_xxxx | UNINA | **UNINA+MASTER** | UNINA; UNITN sequencing | QIAGEN_MASTERWP4_kit | NovaSeq 6000 | BP PRJNA1094419 (Univ. Trento), all 119 DF_/DS_ runs |
| MASTER_WP4_TEAGASC_1 | own | **UNINA+MASTER** (sensitivity: TEAGASC, or excluded) | Teagasc sampling and extraction (MASTER SOP); UNITN library prep and sequencing | QIAGEN_MASTERWP4_kit | NovaSeq 6000 | ENA sample ERS17785789: registered by Teagasc, no runs; 46 sister profiles in BP PRJNA1094419; FT Quijada 2025 ("F.P. and N.S. sequenced") |
| WalshAM_2020 | own | **TEAGASC** | Teagasc (Cotter) | PowerFood | NextSeq 500 | ENA Teagasc, "Cotter lab CS study"; ref |
| BertuzziAS_2018 | own | **TEAGASC** | Teagasc / UCC (Rea, Cotter) | PowerSoil | NextSeq 500 + MiSeq | ENA Teagasc; ref (Walsh AM, Crispie, Cotter, Kilcawley) |
| QuigleyL_2016 | own | **TEAGASC** | Teagasc (Cotter, Beresford, Ross) | PowerFood | HiSeq 1500 | ENA Teagasc; ref |
| LeechJ_2020 | own | **TEAGASC** | Teagasc / APC (Cotter) | Qiagen TissueLyser / GeneAll | NextSeq 500 | ENA Teagasc, "Cotter Lab FF study"; ref (Walsh AM, Macori, Crispie, O'Sullivan) |
| FontanaF_2023 | own | **PARMA** | Univ. Parma Probiogenomics + GenProbio srl | DNeasy PowerFood | MiSeq | FT (Europe PMC affiliations) |
| MilaniC_2019 | own | **PARMA** | Univ. Parma Probiogenomics + GenProbio srl | DNeasy Mastitis Mini | NextSeq 500 | FT (Europe PMC affiliations); shares 9 authors with Fontana |
| WolfeBE_2014 | own | **DUTTON** (sensitivity: separate) | Harvard (Dutton) | PowerSoil | HiSeq 2000 | ref; MG-RAST mgp3362 |
| SaakC_2023 | own | **DUTTON** (sensitivity: separate) | UCSD (Dutton) + PacBio | phenol-chloroform | NovaSeq 6000 at UCSD IGM | FT (PMC9948695 affiliations and methods). PI link only; no shared wet-lab step with Wolfe. |
| GardonH_2025 | own | own | INRAE (SayFood, UMRF Aurillac, MaIAGE) + Genoscope | NucleoSpin Tissue | NovaSeq 6000 at Genoscope | ENA "Genoscope;GSC", project "MetaPDOcheese 3". No author, kit or facility overlap with any other study, and no near-duplicate profiles (closest cross-study pair BC 0.037 but Jaccard ≤ 0.52). **Not linked.** |
| FalardeauJ_2023 | own | own | Univ. British Columbia (S. Wang) | DNeasy PowerFood ("Neasy" typo) | NextSeq 500 | ref; SRA submission |
| SantAnnaMF_2025 | own | own | Univ. Vermont + USDA-ARS | ZymoBIOMICS Microprep | NextSeq 500 | ref; SRA submission |
| PorcellatoD_2016 | own | own | NMBU, Norway | UltraClean GelSpin | MiSeq | ref; MG-RAST mgp14606 |
| YangC_2021 | own | own | Inner Mongolia Agricultural Univ. | DNeasy PowerFood | HiSeq 2000 | ref |
| QuijadaN_2022 | own | own | Vetmeduni Vienna / FFoQSI | innuSPEED | HiSeq 2500 | ENA "University of Veterinary Medicine Vienna". FFoQSI is a MASTER partner, but these data were generated outside MASTER. |
| EscobarZepedaA_2016 | own | own | UNAM, Mexico | other | HiSeq 2000 | ref |
| YasirM_2023 | own | own | King Abdulaziz Univ. | PowerSoil | MiSeq | ENA "King Fahd Medical Research Centre" |
| *DecadtH_2024 (probe only)* | own | own | Vrije Universiteit Brussel (De Vuyst) | other | NovaSeq 6000 | ENA "VRIJE UNIVERSITEIT BRUSSEL". Not linked to any strict study. |

**Links checked and judged not to be lab links:**
- Product types are shared across labs: Grana Padano and Parmigiano Reggiano (UNINA, Parma, YangC), French PDOs (GardonH, UNINA_SM, WalshAM, WolfeBE), Vermont cheeses (WolfeBE, SantAnnaMF; producers are anonymised in SantAnna, so producer overlap cannot be excluded).
- The closest complex cross-lab profile pair is FFOOD_350 (UNINA) vs FontanaF SRR20746826: BC 0.125, Jaccard 0.50, the same PDO type and not a duplicate.

---

## 3. Duplicates and near-duplicates (902 strict + 200 probe = 1,102 profiles)

| Check | Result |
|---|---|
| Same `run_accession` / `experiment_accession` (cohort and all of cFMD) | **None.** |
| Same BioSample (raw strings, plus ERS/SRS secondary accessions resolved to SAM* via ENA for 1,059 of 1,102) | **One pair:** SantAnnaMF SRR30729946 / SRR30729963 (SAMN43831278). It is a submission-linking error, not a duplicate (H-m1). Same label; different cheeses. |
| Identical fastq MD5 among the 1,059 ENA-resolvable cohort runs | **None.** (43 are not resolvable: 23 WolfeBE and 12 PorcellatoD on MG-RAST, 8 TEAGASC_1 non-public.) |
| Identical `n_of_bases` / `n_of_reads` | **None in the cohort.** (cFMD-wide, only YouL_2022 SRR13308535/36, which is outside the cohort.) |
| Re-deposited libraries | The UNINA_SM_2025 BioProjects contain 48 FFOOD_, 7 DF_ and 13 PA/GR libraries with the same codes and read counts as CM_UNINA_FFOOD, DeFilippisF_xxxx and MASTER_WP4_UNINA_1 runs (e.g. PA004 has 46,745,400 reads in both). **cFMD excluded all of them (0 in the cohort).** This confirms the five UNINA datasets share one sample collection. |
| Profiles identical to < 1e-4 relative abundance (21 pairs) | All are **starter monocultures**: 100 % *S. thermophilus* SGB8002 in TEAGASC_1 TGS02-27/28/29/30_0 (Yes), SantAnnaMF SRR30729951 and SRR30729965 (Yes) and WalshAM ERS3466736 (probe). They are different BioSamples with different read counts, so the data are not duplicated, but the feature vectors are identical across 3 lab groups with concordant labels. Also UNINA_SM SRR34820993 (Yes) vs WalshAM ERS3466785 (No): 99.5–99.8 % *L. lactis*, BC 0.003, discordant labels. |
| Near-duplicate complex profiles (≥ 8 SGBs; BC < 0.15 and Jaccard ≥ 0.8) **across lab groups** | **None.** |
| Same, across studies within a lab group | **One:** CM_UNINA_FFOOD FFOOD_350 (Grana Padano DOP >20 months Riserva) vs DeFilippisF_xxxx DF_61 (Grana Padano DOP >20 months), BC 0.122, Jaccard 0.846, both raw and both UNINA. It is not LGO leakage, but it leaks in 22-study LOSO and pooled CV (different product keys). |
| Same, within a study across product keys | BertuzziAS_2018 has 15 pairs. Its 42 keys are 1 cheese trial (Control/D/S × days 0–30 × replicates A–C, from library names). Also QuigleyL_2016 ERS654086~087 and ERS654084~087, and GardonH_2025 AOP19_D1~AOP19_H1 (BC 0.076, both raw). These affect pooled k-fold, conformal calibration and product-cluster bootstrap/permutations only, not LGO. The sample-ID fallback keys are already disclosed (L356). Making Bertuzzi keys = treatment (3 keys) is the cleaner fix. |

**Verdict on leakage.** No duplicate data cross lab groups or the LGO folds. The only cross-key, cross-study near-duplicate (FFOOD_350 ~ DF_61) stays inside UNINA. The lab-level "leakage" in the current 18-group LGO comes from **mis-grouped laboratories** (H-C1 and H-M1), not from duplicated samples.

---

## 4. SGB taxonomy check against the source clade strings

**Clade consistency.** Every SGB ID (2,822 across the cohort studies) has exactly one clade string across all studies and MetaRefSGB builds (Mar22, Jan25, unlisted), so there is no feature splitting by database version. All 586 `species` labels in `phase1_top_sgbs_v3.csv` equal the `s__` field of their clade. 149 of the 586 kept SGBs carry uncharacterised names (GGB…_SGB…, Genus_SGB…, Genus_sp_…). None of these is named in the manuscript text; one appears in T4 (item 4.2 below).

### 4.1 The five masked starters
`STARTER_SPECIES` (L86–92) matches exactly 5 clades:

| SGB | Species |
|---|---|
| SGB8002 | *Streptococcus thermophilus* (g__Streptococcus) |
| SGB7985 | *Lactococcus lactis* |
| SGB7984 | *Lactococcus cremoris* |
| SGB7048 | *Lactobacillus helveticus* |
| SGB7020 | *Lactobacillus delbrueckii* |

All match the Supplementary Methods names. Add the IDs there (H-m4).

### 4.2 T4 rows (26) and manuscript taxa
Each name is checked against its clade string:

| Name used | SGB | Clade check | Note |
|---|---|---|---|
| *Lactobacillus delbrueckii* | SGB7020 | OK | masked starter |
| *Lacticaseibacillus paracasei* | SGB7142 | OK | |
| *Leuconostoc mesenteroides* | SGB7126 | OK | guild "Starters" in code, "adjunct/vat taxon" in S4; harmonise the wording |
| *Enterococcus faecalis* | SGB7962 | OK | |
| *Limosilactobacillus fermentum* | SGB7106 | OK | |
| *Lactococcus cremoris* | SGB7984 | OK | masked starter |
| *Brevibacterium aurantiacum* | SGB16639 | OK | |
| *Corynebacterium casei* | SGB17127 | OK | |
| *Glutamicibacter arilaitensis* | SGB16749 | OK | |
| *Lactococcus laudensis* | SGB7991 | OK | |
| *Streptococcus raffinosi* | SGB8005 | OK (valid name, 2024) | single-study trace signal (H-m4.3) |
| *Thermus thermophilus* | SGB17566 | OK (p__Deinococcota…g__Thermus) | Teagasc lab signal (H-M2) |
| *Lactobacillus helveticus* | SGB7048 | OK | masked starter |
| *Psychrobacter immobilis* | SGB10459 | OK, but the name also covers SGB10451 (rank 209), SGB92575 (rank 307) and a 4th SGB in the union | add the ID |
| *Lactiplantibacillus paraplantarum* | SGB7201 | OK | Teagasc-weighted (H-M2) |
| *Lacticaseibacillus casei* | SGB7143 | OK | |
| *Acinetobacter baumannii* / *A. johnsonii* | SGB10343 / SGB10398 | OK | kit-risk flag consistent |
| *Marinilactibacillus psychrotolerans* | SGB7876 | OK | |
| *Lentilactobacillus buchneri* / *parabuchneri* | SGB7220 / SGB7217 | OK | |
| "Psychrobacter sp FME13" | SGB69382 | OK, but an **unnamed strain-designation species** | format as *Psychrobacter* sp. FME13 |
| *Pseudomonas helleri* | SGB12098 | OK, but the name also covers SGB89058 (rank 388) | add the ID |
| *Schleiferilactobacillus harbinensis* | SGB7136 | OK | |
| *Lactococcus lactis* | SGB7985 | OK | masked starter |
| *Lacticaseibacillus rhamnosus* | SGB7144 | OK | T4 includes rank 27 but skips rank 26, *Loigolactobacillus coryniformis* SGB7198; state the T4 selection rule |

**Genus usage.**
- All genus names follow the post-2020 *Lactobacillaceae* split consistently (*Lacticaseibacillus*, *Limosilactobacillus*, *Lactiplantibacillus*, *Lentilactobacillus*, *Schleiferilactobacillus*, *Loigolactobacillus*). *Lactobacillus* is used only for *delbrueckii*, *helveticus* and the host-associated species.
- No "*Lactobacillus casei/paracasei/rhamnosus*" relics appear.
- The only genus inconsistency is the ambiguous "*L.*" abbreviation (H-m4.4).
