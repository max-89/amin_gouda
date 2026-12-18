# E. References fact-check (references.bib vs manuscript_ijfm_cas_sc.tex)

## Scope and limits (read first)
- Bib: 84 entries; tex cites 84 distinct keys. Cross-check: 0 uncited bib entries, 0 citations without a bib entry.
- Task 1 (metadata) was done through the Crossref REST API (the Scite MCP free quota was exhausted, 250/250 calls, resets 2026-12-21) plus DataCite for the Zenodo record. 82 of 84 entries were matched by DOI to Crossref with title, year, volume, pages/article number and journal all consistent with the bib. No retraction or withdrawal flag was seen in the Crossref records returned (Crossref relation field only; the Scite editorial-notice check was not run).
- Task 2 (claim support) could NOT be completed by retrieving abstracts or full text. After the Scite quota ran out, a bulk OpenAlex abstract fetch was blocked by the auto-mode classifier, so I stopped rather than work around it. The claim-level verdicts below are therefore plausibility checks against titles and general knowledge, not quotation-level checks. Every item marked "UNVERIFIED-CLAIM" needs a human or Scite check after 2026-12-21.

## Problems first

| key | issue | evidence | verdict | exact fix |
|---|---|---|---|---|
| ISO2013 | Standard edition likely superseded. ISO 11816-1:2013 was reported (by the user's earlier cross-check in this project) as withdrawn and replaced by ISO 11816-1:2024. No DOI. I could not open iso.org (HTTP 403) to confirm. | Not verifiable here. | METADATA-ERROR (probable; confirm on iso.org) | If the 350 mU/L limit is taken from the 2013 text, keep it and add "(withdrawn; replaced by ISO 11816-1:2024)". Otherwise cite the 2024 edition: `title = {Milk and milk products: Determination of alkaline phosphatase activity. Part 1: Fluorimetric method for milk and milk-based drinks (ISO 11816-1:2024)}, year = {2024}`. Check the title and part wording against the iso.org page before editing. |
| Dudek2024 | Cited as an arXiv preprint, but the paper has been published in a journal (OpenAlex record for the same title: Machine Learning with Applications, 2024, DOI 10.1016/j.mlwa.2024.100607, published 2024-11-14). | OpenAlex returned that record when queried by the arXiv DOI. | METADATA-ERROR (outdated, not fabricated) | Replace with `@article{Dudek2024, author={Dudek, N.K. and Chakhvadze, M. and Kobakhidze, S. and Kharebava, O. and Shaikh, N.}, year={2024}, title={Supervised machine learning for microbiomics: Bridging the gap between current and best practices}, journal={Mach. Learn. Appl.}, doi={10.1016/j.mlwa.2024.100607}}`. Volume, article number and the full author list were not checked; fill them from the journal page. |
| Decadt2024 | Used in the Discussion as the source of "unseen DecadtH_2024 Gouda cheeses labeled pasteurized". The bib title concerns decarboxylase activity of a non-starter LAB, which fits a Gouda study, but the pasteurized label of the metagenomes was not checked. | Metadata matches Crossref (AEM 90, e01655-23). | UNVERIFIED-CLAIM | Confirm in the paper's methods that the cheeses were made from pasteurized milk. |
| Alexa2024 | Cited for NSLAB and "plant bacteria" entering pasteurized cheese from survivors, biofilms, wooden vats and hot-water lines. The title is a blue-veined cheese microbiome and resistome study. The wooden vat and hot-water-line mechanism is not clear from the title. | Metadata matches Crossref. | UNVERIFIED-CLAIM (possible weak fit) | Check that Alexa et al. report pasteurized-milk cheeses with these sources. If not, drop it from the group \citep{Somers2001,Didienne2012,Quigley2016,Alexa2024}. |
| Giagnoni2026 | Cited twice: (a) total-DNA sequencing detects cells killed by pasteurization, (b) SGB profiles cannot separate milk-derived cells from dead DNA. The title (raw milk storage temperature legacy in cheese microbiome composition) does not obviously cover (a) or (b). | Metadata matches Crossref (FEMS Microbiol Lett 373, fnag046). | UNVERIFIED-CLAIM | Check the paper for a DNA-versus-viability result. If it is absent, cite Kable2019 alone for both statements. |
| Reuben2023 | Specific numbers (824 profiles; 55.6% genus variance for technical/experimental factors; 1.8% for pasteurization in a ripening model) are cited to it three times. | Metadata matches Crossref (iScience 26, 105744). Numbers not checked against the text. | UNVERIFIED-CLAIM | Check against the paper (abstract and results). |
| Tzora2026 and Wolfe2014 | "weak or absent pasteurization effects once geography and recipe are modeled" is attributed to the pair plus Reuben2023. Wolfe2014 (137 rind communities) is a rind ecology paper and probably does not model pasteurization. The "322 multi-country profiles" for Tzora2026 is also unchecked. | Metadata matches Crossref. | UNVERIFIED-CLAIM (possible overreach for Wolfe2014) | If Wolfe2014 has no pasteurization analysis, change to "multi-type surveys of 137 rinds \citep{Wolfe2014} described rind communities..." or drop Wolfe2014 from that clause. |
| Zhang2026 | Cited as support for "domain-robust neural networks did not consistently outperform tree models". The bib title is CRC-TrustBench, a gut-metagenome benchmark. It is also cited for conformal abstention under unfamiliar laboratories. | Metadata matches Crossref (Front Microbiol 17, 1971707). | UNVERIFIED-CLAIM | Confirm both claims in the paper. |
| Romano2025 | Cited for three different points (batch correction not helping; MMUPHin did not significantly raise cross-study AUROC; single-class cohorts bias pooled evaluation). | Metadata matches Crossref (Nat Commun 16, 4227; Parkinson's disease meta-analysis). | UNVERIFIED-CLAIM | Confirm each of the three. |
| Dey2026 | Dataset record, not a paper. Zenodo DOI 10.5281/zenodo.20745131 resolves in DataCite (title "SegataLab/cFMD: v1.3.2", creators include Hrituraj Dey, Edoardo Pasolli, Niccolo Carlino, Vitor Heidrich, year 2026). Crossref returns 404 because it is a DataCite DOI. | DataCite record. | OK (note) | None. The bib author string "Dey, H. and Pasolli, E. and Carlino, N. ..." matches the record. Zenodo DOI is a version DOI. Use the concept DOI if the journal wants one. |
| Nygaard2016 | Crossref issued year is 2015 (online first); print issue is 17(1), January 2016. | Crossref. | OK (note) | Keep 2016. |

## Entries with no problem found in metadata (82 of 84 matched by DOI)
Year, volume, pages/article number, journal and title match Crossref for: Alewijn2018, Alexa2024, ArraizFernandez2026, Barber2023, Barbu2021, Bertuzzi2018 (Crossref shows the DOI as article number, the bib's e00211-17 is the usual form), Bettera2026, BlancoMiguez2023, Bokulich2013, Breiman1996, Carlino2024, Chavarri1998, Cocconcelli2023, Decadt2024, Delcenserie2014, DerSimonian1986, deSantAnna2025, Didienne2012, Dobrovolny2022, EFSA2021 (page field absent in Crossref; e06576 is the usual article number), EscobarZepeda2016, Falardeau2023, Fontana2023, Foxx2025, Fretin2018, Gardon2025 (bioRxiv, no volume), Gatti2014, Giagnoni2026, Gloor2017, Hartung2001, Higgins2002, Irlinger2024, Kable2019, Leech2020, Licitra2023, Liu2026, Lofstrom2015, Ma2022, Magarelli2024, Markuskova2021, McAuley2015, Milani2019, Mohamed2023, Montel2014, Neviani2024, Nygaard2016, OSullivan2015, Pellegrino1997, Porcellato2016, Quigley2012, Quigley2016, Quijada2022, Reuben2023, Romano2025, Saak2023, Sabater2026, Sadurski2026, Salazar2018, Salter2014, Sibono2024, Sidik2002, Somers2001, Stellato2015, Thomas2019, Todaro2021, Topcuoglu2020, Tzora2026, Unno2022, Valentino2025, VanHoorde2010, Volkmann2019, Vovk2013, Vovk2022 (book, no volume), Walsh2018, Walsh2020, Wirbel2019, Wirbel2021, Wolfe2014, Yang2021, Yasir2023, Zhang2026.
- No entry was found to be non-existent (no NOT-FOUND). 2026 entries (ArraizFernandez2026, Bettera2026, Giagnoni2026, Liu2026, Sabater2026, Sadurski2026, Tzora2026, Zhang2026) all resolve in Crossref.
- Not checked for retraction by Scite (quota). Run `verify_papers` on the DOI list after 2026-12-21 for editorial notices and predatory-journal flags.

## Citation-claim review (Task 2): status by claim (plausibility only; none confirmed from text)
| cited claim (tex line) | source | status |
|---|---|---|
| Fluorometric ALP limit 350 mU/L (l.69) | ISO2013, EFSA2021 | OK if ISO edition note above is handled |
| Tentative 10 mU/g bovine benchmark; ALP reactivation; stretching above 60 C (l.69, 343) | EFSA2021 | UNVERIFIED-CLAIM |
| Grana Padano core ALP below 300 mU/kg, periphery above 3e5 mU/kg (l.69) | Pellegrino1997 (title: heat load gradient in moulding, Grana Padano) | Topic fits; numbers UNVERIFIED |
| Pecorino 80 C scotta cooking: outer 3.07 mU/g, core about 111 mU/g; above 90 C both below 10 mU/g (l.69) | Licitra2023 | Topic fits; numbers UNVERIFIED |
| High baseline ALP in non-bovine milk (l.69) | Todaro2021 (Pecorino Siciliano ALP survey) | Topic fits; UNVERIFIED |
| No ALP reactivation over 180 days in ewe-milk cheese; lactoperoxidase fell in pasteurized and summer raw cheese (l.69) | Chavarri1998 | Topic fits; UNVERIFIED |
| Volatile, metabolomic, peptidomic profiles tested within single varieties (l.69) | Alewijn2018, Barbu2021, Sibono2024 | Titles fit |
| Herve/Gouda/Irish raw-milk richness (l.73) | VanHoorde2010, Quigley2012, Delcenserie2014, Salazar2018 | Titles fit |
| E. faecalis enriched in raw-milk Herve rinds, hygiene marker (l.345) | Delcenserie2014 | UNVERIFIED |
| Factory pasteurization lowers raw-milk enterococci by about 4 log cfu/mL (l.345) | McAuley2015 | UNVERIFIED (number) |
| Wooden-vat biofilms raise leuconostocs in pasteurized milk within 1 min (l.345) | Didienne2012 | UNVERIFIED (number) |
| T. thermophilus causes pink discoloration (l.185, 303) | Quigley2016 | OK (title) |
| Curd fermentation kept cheese communities distinct from equipment swabs (l.75) | Stellato2015 | Topic fits; UNVERIFIED |
| High curd cooking 52-56 C in hard Italian cheeses (l.343) | Valentino2025, Bettera2026 | UNVERIFIED (temperature range) |
| NWC back-slopping selects thermophilic acid-tolerant LAB (l.343) | Neviani2024 | OK (title) |
| L2 logistic regression matched random forest (l.337) | Topcuoglu2020 | OK (known finding of this paper) |
| Exchangeability failure voids conformal coverage (l.181, 349) | Barber2023 | OK |
| Class-conditional (Mondrian) conformal (l.175) | Vovk2013, Vovk2022, Lofstrom2015 | OK |
| CLR for compositional data (l.148) | Gloor2017 | OK |
| Batch correction on unbalanced designs erases biology (l.154) | Nygaard2016, Foxx2025, Romano2025 | Nygaard2016 and Foxx2025 fit by title; Romano2025 UNVERIFIED |
| HKSJ and DL pooling (l.171) | DerSimonian1986, Higgins2002, Hartung2001, Sidik2002 | OK |
| Stacking (l.160) | Breiman1996 | OK |
| Reagent contaminants (l.185) | Salter2014 | OK |
| Prospective ring trial "cf." (l.354) | Dobrovolny2022 (DNA metabarcoding ring trial, meat species) | OK as a "cf." |
| Study-level cohort descriptions in the cohort table (Falardeau2023, Saak2023, deSantAnna2025, Gardon2025, Walsh2020, Wolfe2014, etc.) | respective papers | Only cohort attribution, not a factual claim. Fits titles. |

## Cross-check outcomes
- UNCITED: none.
- Missing from bib: none.
- MISATTRIBUTED (confirmed): none confirmed; the candidates above are UNVERIFIED-CLAIM, not confirmed errors.
- RETRACTED: none seen (Crossref only).
