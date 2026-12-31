# CHRONOS fact check · December 31, 2026

Claude opened each reference in `final/paper.md` at its source and compared it with the paper's wording. This is an AI check, not an independent human review. Reference numbers follow the paper.

**Result: no claim in the paper was contradicted. Fifteen of 18 references were read at source. Three could not be opened (11, 13, 15), and one link in reference 1 could not (the journal PDF).**

| Ref | Claim checked | Result | Where |
|---|---|---|---|
| 1 | Online May 21, 2007; issue June 14, 2007; 42 trials; heart attack odds ratio 1.43 (1.03 to 1.98) | Confirmed | PubMed record 17517853 (Epub and SO lines, abstract). The NEJM PDF link itself was not reachable |
| 2 | FDA alert dated May 21, 2007, updated May 31 | Confirmed | Oklahoma DUR packet, PDF page 69 (a scanned copy of the FDA page; read as an image) |
| 2 | Aug 14, 2007 approval adding a boxed warning for congestive heart failure | Confirmed | Letter S-028, text and signature 8/14/2007 |
| 3 | Nov 14, 2007 approval adding myocardial ischemia to the box | Confirmed | Letter S-031, signature 11/14/2007; label box title "Congestive heart failure and myocardial ischemia" |
| 4 | Sep 23, 2010: restrictions announced, REMS required, independent re-reading of RECORD required | Confirmed | GSK 6-K of that date; the FDA 2011 letter names its own Sep 23, 2010 notification letter |
| 4 | REMS approved May 18, 2011 | Confirmed | Letter signature 05/18/2011 |
| 5 | 2011 box names congestive heart failure and myocardial infarction; analysis of 52 trials | Confirmed | 2011 label, box and section 5.2 |
| 5 | Retail pharmacy supply ends after Nov 18, 2011 | Confirmed | Reproduced FDA notice (secondary copy) |
| 6 | Duke re-reading: heart attack hazard ratio 1.13 (0.80 to 1.59); online June 5, 2013; same as original result | Confirmed | PubMed records 23895806 and 23895802 |
| 7 | May 7, 2014 approval; names the Nov 25, 2013 notification; ends certification and restricted dispensing; a training-only REMS continues | Confirmed | Letter pages 1 to 3, signature 05/07/2014 |
| 8 | 2014 box names heart failure only; RECORD heart failure 61 of 2,220 against 29 of 2,227 | Confirmed | 2014 label, box and section 5.1 |
| 9 | Dec 16, 2015: REMS no longer required | Confirmed | Letter signature 12/16/2015; FDA communication dated 12-16-2015, which also dates the earlier communication to Nov 25, 2013 and names metformin and sulfonylurea |
| 10 | Sept 2016 label keeps the heart failure box | Confirmed | Label, "Revised: 09/2016" |
| 11 | Nov 25, 2013 news report quoting FDA | Not opened (site refused) | The date and substance are carried by references 7 and 9, both confirmed |
| 12 | MeSH records for the three terms | Pages opened; tree placement not re-read | Lookup only |
| 13 | ASHP 2021 guideline, addendum process | Not opened (site refused). PubMed lists the guideline (33954417) | The addendum wording still needs a human or PC read |
| 14 | Chekol and Stuckenschmidt, TIME 2019; valid time and transaction time | Confirmed | Dagstuhl record |
| 15 | Batsakis et al., Semantic Web | Not opened (site refused) | Bibliographic details still need a read |
| 16 | Invokana July 25, 2017 approval; boxed warning for lower limb amputation; section 5.1 | Confirmed | Letter signature 07/25/2017; label "Revised: 07/2017" |
| 17 | Aug 18, 2020 approval removing the box; section 5.1 keeps the risk | Confirmed | Letter signature 08/18/2020; label lists "Boxed Warning, Lower Limb Amputation, Removed 08/2020" |
| 18 | FDA communication Aug 26, 2020; risk "remains and is still described" in Warnings and Precautions | Confirmed | FDA page, dated 8-26-2020 |

## Still open
- References 11, 13 and 15 need opening from a PC or by a human reader. If 11 stays unreadable, cite 7 and 9 for the November 25 date and drop 11.
- The original FDA page for the Nov 25, 2013 communication now returns "not found" on fda.gov. The paper already relies on the signed 2014 letter and the 2015 communication.
- No source documents were copied into the repository.

## How to repeat
The session's network must allow www.accessdata.fda.gov, www.fda.gov, www.sec.gov, www.ncbi.nlm.nih.gov, fda.report, oklahoma.gov and drops.dagstuhl.de. PubMed's web pages show a robot check; the same records are served as text by `https://www.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=17517853,23895806,23895802&rettype=medline&retmode=text`.

## Added Dec 31, 2026 · reference 19 and the page 9 numbers

Reference 19 (FDA Safety-related Labeling Changes database) was read at source by script on Dec 31, 2026; every product page opened (3,295, none failed). The page 1 and page 9 numbers come from `scale_case.py` and are listed in `scale/RESULTS.md`. Status: Ours checked. A fresh agent recomputed them independently and spot-checked 12 products against FDA's live pages. The reasoner totals (12,793 runs, 53,056 decisions, 16,733 early flags) were produced once and not independently re-run.

## Added Dec 31, 2026 · v1.0.0 claims

| Claim in the paper | Source | Status |
|---|---|---|
| 3,029 of 3,029; SQL 2,633; effective dates only 2,495; no dates 1,982; 95 unknown, 301 reject (pages 1, 8) | `bench/scores_first_run.json`, key frozen in commit 147d64d before the first reasoner run (611d96c) | Ours checked for the key (separate agent); the scoring itself is not independently re-run |
| 94 expected answers in the file, 8 unknown; consistent, no unsatisfiable class, about a second (page 7) | `final_build.py` `check_keyed`; `check_profile.py final/CHRONOS.ttl` | Ours unchecked until the mock judges' re-runs are read (see `competition/MOCK_JUDGING.md`) |
| 1,691 triples, 39 classes and 33 properties of its own, 134 individuals (page 9) | counted from `final/CHRONOS.ttl` by script | Ours unchecked, same note |
| 53,056 decisions, all proven yes or no; 26,004 in effect but not yet shown; identical when later records are deleted; 25,586 runs in about six minutes on four cores; 31 products left out (page 9) | `scale/stats.json`, `scale/RESULTS.md` | Ours unchecked (the v0.9.0 numbers were rechecked by a fresh agent; the v1.0.0 re-run was not) |
| No lift: 13.4% against 12.9%, 11.1% against 12.4% | `scale/anticipation.json`; plan committed first (a09d3e7) | Ours checked: a fresh agent re-ran it and recomputed it with its own script, Dec 31 (`scale/ANTICIPATION_CHECK.md`). The same check found the old "82% / 84% already changed" note wrong (right: 69% and 38%); that note was never in the paper |
| Biolink 4.6.0; IAO, SEPIO, ECO, HP, ChEBI, RxNorm identifiers (page 7) | each term read in the source ontology's own file on Dec 31 | Verified by Claude at source; not by a second agent |
| The two quoted FDA sentences on the deciding links (ontology file) | FDA Drug Safety Communication (fda.report copy, Dec 2015 update) and FDA bulletin of Aug 26, 2020 | Verified by Claude at source |
| References 20 to 24 as described on page 4 | `competition/SOURCE_REGISTER.md` | Verified by research agents at source; reference 24 is a repository clone read on Dec 31 |
| "FDA's site first showed the August 18, 2020 letter": not found, so the file answers unknown (page 5) | no source found | Stated as unknown |

## Added Dec 31, 2026 (night) · edition 2.0.0 claims

Reference numbers below are the new paper's (25 references).

| Claim in the paper | Source | Status |
|---|---|---|
| Nov 25, 2013: FDA required label changes and a lighter programme (pages 1 to 3) | FDA letter signed 03/21/2014, quoted in the ontology: "On November 25, 2013, we sent a letter invoking our authority under section 505(o)(4)..."; the May 7, 2014 approval letter names "our November 25, 2013, Safety Labeling Change Notification and REMS Modification Notification letter" | Verified by Claude at source |
| A public FDA release of that date existed (reference 6) | PMC4002287, a 2014 review, lists as its reference 17 "FDA requires removal of certain restrictions on the diabetes drug Avandia. 2013 Nov 25" with the fda.gov address. Read directly by curl on Dec 31 | Verified at one remove: the FDA page itself is "not found" today |
| 163, 8, 354 and 4 days | date arithmetic on the signed and database dates in the file; `final_build.py` `check_history` and `GAPS` | Ours checked by the build |
| Hormone-therapy announcement Nov 10, 2025; Vivelle-Dot approval signed Oct 30, 2026; shown by the database Nov 3, 2026 | FDA announcement; Drugs@FDA letter; feed record `feed1352` (pulled 2026-12-31T06:13:03Z) | Verified by a source-check agent (`competition/notes/sources_v11.md`) |
| Enjuvia: database date 11/14/2025, letter signed 02/12/2026 | feed record `feed1338`; signed letter | Same; the paper states the conflict and does not resolve it |
| "A changes-being-effected supplement can be in use before approval" (page 9 limits) | FDA guidance, Safety Labeling Changes: Implementation of Section 505(o)(4), July 2013, footnotes 8 and 9 | Verified by the source-check agent |
| 179 expected answers; 87 real, 92 invented; 14 unknown; 61 days | counted from `final/CHRONOS.ttl`; re-derived by `final/selfcheck.py` and by `final_build.py` `check_keyed` | Ours checked by the build on every run; round-two judges re-ran it (see `competition/MOCK_JUDGING.md`) |
| 268 "known" answers on 11 real days unchanged with later records removed | `final_build.py` `check_cut` | Ours checked by the build; judges asked to attack it |
| 15 real review questions, the undated class wrong on 4 | computed once by script on Dec 31 from the file | Ours unchecked by a second agent |
| 4,360 of 4,360; strong SQL 4,360; 3,517; 2,955; 155 unknown; 528 refused | `bench/scores_v2.json`; key frozen in bcab3fe before any system ran | Key and SQL baseline each written blind by a separate agent; the two agree on all 4,360 |
| 3,417 triples; 50 classes and 35 properties of its own; 193 individuals, 57 invented | counted by the build (`check_numbers`) | Ours checked by the build |
| 75 outside identifiers (RxNorm 15, ChEBI 18, MeSH 19, UNII 18, HPO 2, NCT 3) | `final/IDENTIFIERS.md` | Checked by a Sonnet agent: MeSH at NLM, UNII in DailyMed labels, HPO in hp.obo, NCT in PubMed records; RxNorm and ChEBI against secondary copies only. The paper says "secondary copies" |
| Page 9: 3,264 products; 53,056 decisions; 26,004 in effect and not yet shown; cross-check 3,271 of 3,295 | `scale/stats.json`, `scale/CROSSCHECK.md` | Feed numbers re-run under 2.0.0, identical; the cross-check was done by a separate Opus agent |
| Reference 25: OWL-Time, PROV-O (W3C), Biolink Model 4.6.0 | Biolink YAML read at raw.githubusercontent.com. **The two w3.org addresses could not be opened from the cloud session** (host not allowed); they are the standards' canonical addresses | Biolink verified; W3C links need one click from a PC |

## Edition 2.1.0 (checked Dec 31, 2026, overnight)

| Claim | Source | Status |
|---|---|---|
| May 7, 2014 letter calls the November 25, 2013 letter a "Safety Labeling Change Notification and REMS Modification Notification letter" | FDA approval letter, 021071Orig1s047,s048,s049ltr.pdf | Verified word for word in the PDF text |
| Same letter: certification of prescribers and pharmacies and documentation of safe use "are no longer necessary to ensure the benefits of the drug outweigh the risks" | same | Verified word for word |
| May 18, 2011 letter: "potential for an increased risk of ischemic cardiovascular events"; "2010 FDA meta-analysis of 52 trials"; "observational study of Centers for Medicare and Medicaid Services (CMS) data" | FDA approval letter, 021071s039,021410s027,021700s011ltr.pdf | Verified. In the PDF a page header sits between the two quoted sentences; each sentence is exact |
| Titles of the two November 25, 2013 documents | Release: reference 17 of PMC4002287. Safety communication: FDA's old address `Drugs/DrugSafety/ucm376389.htm` forwards to a page named "...fda-requires-removal-some-prescribing-and-dispensing-restrictions", which returns "not found" | Titles verified; neither document is served any longer |
| Two 2013 approvals (January 25 and September 16) changed the Avandia program | May 7, 2014 letter and the Drugs@FDA data file (supplements 44 and 45) | Dates verified. **The 2013 letters themselves were not read.** "Did not end restricted access" is read from the 2014 letter, which removes those requirements |
| Day each letter was shown: Avandia 2011-05-24, 2013-01-30, 2013-09-19, 2014-05-08, 2015-12-17; Invokana 2017-07-28, 2020-08-19; Vivelle-Dot 2024-02-16; Enjuvia 2026-02-12 | Drugs@FDA `ApplicationDocs` table, data file of December 29, 2026 | Verified. FDA does not define the field; reading it as "shown" is ours |
| Invokana 2017 label: "An approximately 2-fold increased risk"; August 2020 label: no boxed warning, section 5.1 Lower Limb Amputation, event rates per 1,000 patient-years in place of "2-fold" | label PDFs 204042s026lbl.pdf and 204042s034lbl.pdf | Verified in the PDF text |
| Vivelle-Dot October 2026 label: boxed warning names endometrial cancer only; contraindications and section 5.1 (stroke, clots) remain; no dementia subsection in section 5 | label PDF 020538s047lbl.pdf | Verified in the PDF text |
| Drugs@FDA dates a document before the labeling database's update date for 2,694 of 3,286 products (82.0%) | `scale/docdates.py` on the Drugs@FDA data file and `scale/crosscheck.csv` | Ours checked: re-run gave the same numbers |
| 214 expected answers (122 real, 92 invented; 12 unknown) re-derived on 67 days; 974 known and 1,186 in-effect answers unchanged on 41 real days; six planted faults refused; 15 review questions, undated class wrong on 4; 75 outside links | counted by the build (`check_keyed`, `check_cut`, `controls`, `check_numbers`) | Ours checked by the build |
| Self-test: 214 of 214 in 185 seconds on a four-core machine | `final/selftest.json`, written by `final_build.py --selftest` | Ours checked by the build |
| The file is outside the OWL 2 EL, QL and RL profiles; OWL 2 DL; consistent; no unsatisfiable class | `check_profile.py` (OWL API profile checkers, HermiT) | Ours checked |
| Giving the commonest answer to each kind of question scores 2,873 of 4,360 | computed from `bench/key_v2.csv` | Ours, computed once; not yet re-run by a second agent |
| This edition gives the same 4,360 answers and the same 52 varenicline decisions | re-runs Dec 31; outputs byte-identical to the committed files | Ours checked (git shows no change) |
| **Edition 2.2.0 (Dec 31, 2026).** Avandia program letters of November 13, 2011 and May 30, 2012; the January 25 and September 16, 2013 letters (shared program; tablet imprint "SB" to "GSK"); none of the four says it changes who may prescribe or dispense | each letter PDF, read by a fresh agent (`competition/judges/round3/source_check.md`, A1 and A2) | Verified at source. This replaces the earlier row that said the 2013 letters were not read |
| The September 16, 2013 letter says the Avandia program "was originally approved on May 8, 2011"; every other letter says May 18 | same report, A1 | Verified at source; recorded in the file as a conflict between sources |
| FDA press release of November 25, 2013: "Given these new results, our level of concern is considerably reduced; thus, we are requiring the removal of certain prescribing restrictions"; the indication will no longer be limited to certain patients | a full-text republication (rxwiki); FDA's own page is gone | **Second-hand.** The paper says "a republished copy" and cites FDA's May 7, 2014 letter beside it |
| May 7, 2014 letter: the approved changes are "the changes outlined in the November 25, 2013 letter"; certification is "no longer necessary to ensure the benefits of the drug outweigh the risks" | the letter PDF (source check, A1 and A4) | Verified at source |
| May 2011 Avandia label limits use to patients already taking it, or not controlled on other drugs and not taking the one other medicine of its class (entry L) | label PDF 021071s039lbl.pdf (source check) | Verified at source |
| Duke's re-reading of RECORD was online by June 5, 2013 (the journal's electronic date); a company summary may have been public from October 2012 | PubMed record; search excerpts of a May 29, 2013 news post | Journal date verified; the earlier date is **second-hand**, so the file bounds the day ("no later than June 5, 2013") |
| Day each new letter or label was shown: Avandia S-031 label 2007-11-19, S-040 letter 2011-11-21, S-041 letter 2012-06-04; Vivelle-Dot S-043 letter 2024-02-16, S-047 label 2026-10-30 and letter 2026-11-04 | Drugs@FDA `ApplicationDocs` table, data file of December 29, 2026 | Verified in the file. FDA does not define the field (source check, F: one Avandia label carries a date one day before its letter was signed); the paper says FDA defines neither date |
| Invokana, August 26, 2020: heart and kidney results showing "significantly enhanced benefit"; amputation risk, "while still increased with canagliflozin, is lower than previously described" | FDA safety communication (source check) | Verified at source |
| 5 of 32 menopausal estrogen products in FDA's labeling database show a Boxed Warning change after November 10, 2025; with Enjuvia dated by its signed letter the changes fall on two days, 94 and 354 days later | `scale/hormone_class.py` on `scale/srlc_changes.csv`; product list and rule by a fresh agent in `scale/HORMONE_CLASS.md` | Ours checked: the agent's count, an independent recount by the main session, and the build's own recount agree. Likely an undercount (three more products changed that day with no Boxed Warning entry) |
| 303 expected answers (211 real, 92 invented; 15 unknown) on 76 days; 2,549 known and 1,556 in-effect answers unchanged on 50 real days; twelve planted faults refused; 19 review questions: no dates 7 wrong, dated match by drug name 5 wrong; 5 real links from 3 notices; 58 classes, 36 properties, 239 individuals | counted by the build (`check_keyed`, `check_cut`, `controls`, `check_numbers`) | Ours checked by the build |
| Edition 2.3.0. The day each label reached DailyMed (DailyMed's own "Published Date", which it defines as the day a label is published there for public view): Avandia version 6, May 12, 2014; Invokana version 24, August 25, 2020; Vivelle-Dot version 19, November 5, 2026; Minivelle version 22, November 16, 2026; Vivelle: no 2026 version (newest is version 5, November 14, 2017) | DailyMed pages and archives, read by a fresh agent December 31, 2026: `competition/judges/round4/source_check.md` items 6 and 11 | Verified at source (first-hand) |
| Avandia, February 3, 2011: supplement S-038, signed "02/03/2011"; the box heading changes from "...AND MYOCARDIAL ISCHEMIA" to "...AND MYOCARDIAL INFARCTION" (the first label to say so) and the indication is limited; Drugs@FDA data file: letter 2011-02-03, label 2011-02-04 | FDA letter and label PDFs and the data file: `competition/judges/round4/source_check_2.md` part A | Verified at source (first-hand). The paper's earlier date for this limit (May 18, 2011) was wrong and is corrected |
| Avandia, August 14, 2007: supplement S-028 is the first label headed "WARNING: CONGESTIVE HEART FAILURE"; data file letter date 2007-08-17 | the same file, table A4 | Verified at source (first-hand) |
| The May 2011 Avandia label prints no RECORD heart-failure counts; the May 2014 label does (61 of 2,220 against 29 of 2,227), the earliest found on Drugs@FDA; the May 2011 label's reference list cites the RECORD report as "Lancet 2009, 373:2125-35" | `source_check.md` items 4 and 12 | Verified at source (first-hand). Not confirmed: that the counts were already in the 2009 report (PubMed and The Lancet are blocked here), so the paper does not say so |
| Mahaffey et al., Am Heart J 2013: the title reads "Results of a reevaluation of cardiovascular outcomes in the RECORD trial" | search extract: `source_check.md` item 2 | Second-hand; PubMed record 23895806 not opened from here. Open for a human |
| FDA's page of hormone therapies with updated labels lists nine products (eight estrogens), with no dates beside them; Drugs@FDA approval dates: Minivelle and Vivelle October 30, 2026, five others February 12, 2026 | `source_check.md` items 3 and 13 | Verified at source (first-hand) |
| Biolink Model 4.6.0: has_active_ingredient (domain Drug, range MolecularEntity, under has_part); classes ChemicalEntity, MolecularEntity, ChemicalMixture; knowledge_level and agent_type with their listed values | Biolink's OWL file: `source_check_2.md` part B | Verified at source (first-hand) |
| Substance records: metformin UNII 9100L32L2N (hydrochloride 786Z46389E), glimepiride UNII 6KY687524K | DailyMed label pages for Avandamet and Avandaryl: `source_check_2.md` part C | Verified at source (first-hand). Their RxNorm numbers (6809, 25789) are second-hand, from search extracts |
| Prior work on two timelines in RDF: Tansel, Wu and Wang, "Time Travel with the BiTemporal RDF Model", Mathematics 13(13):2109, 2025; Meijer, Bi-VAKs, master's thesis, TU Delft, 2022 | web search December 31, 2026 (publisher and repository pages in the results; not opened in full) | Existence and titles confirmed; contents read only as abstracts. The paper cites them as related work and claims no comparison |

**Still open for a human or a PC:** click the two w3.org links in reference 24; references 18 to 23 where earlier notes say "abstract only"; FDA's own copy of its Nov 25, 2013 release (gone from fda.gov; the paper quotes a republished copy and says so); the Avandamet and Avandaryl letters of May 2014, not opened.

## Edition 2.3.0, final build (Dec 31, 2026)

| Claim | Source | Status |
|---|---|---|
| 408 expected answers re-derived on 92 days, 0 differ (pages 1, 4, 7) | `final/selftest.json` (the script the file carries, run as a stranger would, 1,010 seconds on four cores) and the build's own `check_keyed` | Ours checked: two code paths agree; the independent check traced the paper's numbers to these files. It did not re-run the reasoner |
| With the future removed on 66 real days, 7,799 answers unchanged, 0 moved; 8,097 answers about records not yet existing are "not yet", 1,000 unknown, 0 yes (pages 1, 4) | `final/selftest.json` (carried script, 1,337 seconds) and the build's `check_cut` (5,564 known and 2,235 in effect) | Ours checked, as above |
| OWL 2 DL; consistent under HermiT; no unsatisfiable named class; 12 planted faults each refused; the carried builder reproduces the file (page 7) | `check_profile.py final/Daybook.ttl` (8,181 triples, 3,312 axioms) and the build log of Dec 31 | Ours checked by script; no second reasoner |
| A second build gives the same two files byte for byte | direct comparison after the build (D260), in place of `--verify` | Ours checked by script |
| The 4,360-question test, the varenicline case and the whole-database run give the same answers under 2.3.0 (pages 8, 9) | re-runs on a copy of the final sources, Dec 31: last lines of `bench/RESULTS_v2.md`, `fresh/RESULTS.md`, `scale/RESULTS.md` | Ours checked by script (repeat runs) |
| Embedding test: 46.9% at random, 1.9% split by date (signing plus 30 days), counting 2.8% (page 9) | `scale/embedding.json`; plan `scale/EMBEDDING_PLAN.md` committed before the script | Ours checked: a fresh agent read the script against the plan and the numbers against the file; it did not re-run the training |
| 86% of the random split's scored test changes share product and signing day with a training change (page 9) | `scale/embedding_overlap.py`, `embedding_overlap.json` (86.4%); counted afterwards, not planned | Ours checked: the independent check's own count was 86 to 87% |
| Flag rule: 5,981 flags, 13.4% against 12.9%; like-for-like lift 1.19 (1.03 to 1.38); 59.8% with same-day changes; planned reasoner check not run (page 9) | `scale/anticipation.json`, `scale/ANTICIPATION_CHECK.md`, amendment in `scale/ANTICIPATION_PLAN.md` | Ours checked (the anticipation check re-ran the planned numbers); the like-for-like and same-day figures are that check's own, unplanned |
| Seventeen of 18 real products point to an FDA substance record; three dated records for the Vivelle-Dot approval of October 30, 2026 and the letter's date in a note (pages 3, 5, 7) | counted from `final/Daybook.ttl` | Ours checked: found by the independent check, corrected, recounted by script |

The independent check and what was done about each finding: `review/final_check_2.3.0.md`.
