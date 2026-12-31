# {{NAME}} | What was known that day, and what was already in effect?

A hospital pharmacist reads an FDA notice about a formulary drug. Which line of the monograph must be reopened? What did the record support a week earlier?

**One change, up to three days.** FDA announces a label change on one day, signs it on another, and the label reaches DailyMed on a third. The order varies. [6–15, 25]

[[figure: order of events]]

**What {{NAME}} does.** It ties each line of a drug record to the finding it rests on, and each FDA action to the finding it revises. Mark a day, and a reasoner answers yes, no or unknown: what the records shown by then supported, what was in effect, and what was in effect but not yet visible.

| Criterion | What this entry shows († used code outside the two files) | Pages |
|---|---|---|
| Temporal modeling | Up to three days per change. Intervals, corrections and days known only within limits, on real FDA records. | 2–5 |
| Correctness, no leakage | 120 invented cases: 4,360 of 4,360.† On 66 real days, the future removed: no answer on a record then on file moves. | 4, 8 |
| Ontology rigor | OWL 2 DL, consistent in HermiT. The file carries its answer key, a seal and three scripts: test, builder, future removal. | 7 |
| Feasibility | FDA's database loaded by script: 3,295 products; its two databases disagree on 24 of their latest dates.† | 9 |
| Workflow impact | A named answer for a change announced but not yet in effect, and for one in effect but not announced. | 5, 6 |

**What it does not show.** A database program written blind scored the same 4,360. The invented cases test our own rules. No pharmacist has reviewed it. The rest re-runs from the file alone (page 7). Code for †: [github.com/dsproductsforward-sys/Daybook](https://github.com/dsproductsforward-sys/Daybook).

<!-- End of page 1. -->

## Worked example | Up to three days per change

The committee entries are illustrative; the studies, labels and FDA actions are public records. Nothing here is clinical advice.

### 1. Three entries, each tied to its own evidence

**A · Access.** Entry A records why Avandia (rosiglitazone) could be dispensed only under special controls: a possible increase in heart attack and other ischemic events. In May 2007 a pooled analysis of 42 trials put the odds ratio for heart attack at 1.43 (95% confidence interval 1.03–1.98). [1] In 2010 FDA announced restrictions and required an independent re-reading of the RECORD trial. On February 3, 2011 the label limited who could take it (entry **L**). On May 18, 2011 FDA approved a restricted-access program (certified prescribers and pharmacies, enrolled patients), citing its own 2010 analysis of 52 trials and a Medicare study. [3, 4]

**B · Heart failure.** Entry B records the boxed warning for congestive heart failure, in a box since August 14, 2007. [2, 4] Each rests on its own finding: a change to one must not reopen another.

### 2. What the record supported, day by day

| End of day | Public and shown by then | What the record supports |
|---|---|---|
| Dec 1, 2011 | Restricted access, signed May 18 and shown May 24. [3, 4] | A, L and B stand. |
| Nov 24, 2013 | Duke's re-reading, online by June 5: hazard ratio 1.13 (0.80–1.59). [5] | All stand. Proven: no notice on file against any. |
| Nov 25, 2013 | FDA requires certain restrictions removed, citing the re-reading. [6] | Reopen A and L; B stands. Restricted access goes on. |
| May 7, 2014 | Nothing new. That day FDA signs a new label and a lighter program. [7] | In effect: A and L are out of date. Known: still shown as in force. |
| May 8, 2014 | The approval is shown. Heart attack leaves the box; heart failure stays. [7] | Known too: A and L are out of date. B is proven current. |

**Announced is not in effect.** For 163 days, November 25, 2013 to May 6, 2014, entry A was under review while the restriction it described was still the rule. (Four letters from 2011 to 2013 modified the program; none states a change in who could prescribe or dispense.) The file gives those days their own class, AnnouncedAhead: the rationale has been revised, and the rule has not yet changed.

**Three kinds of answer.** **Known**: what the records public and shown by the selected day support, including what they showed as in force. **In effect**: what was in force that day, from every record signed by then, seen or not. **Looking back**: answers that need a record that arrived later, such as "in effect, not yet shown"; on the day itself these are unknown. Each answer is yes, no or unknown; a missing or bounded day gives unknown. "In effect" means signed by FDA, whenever a hospital learned of it. "Shown" means the first day a public source on file carried the record: a Drugs@FDA letter date, FDA's labeling database, an FDA web page or DailyMed, each its own record. FDA defines none of these as a posting date.

### 3. Exactly what changed, and what did not

Duke reviewers re-read suspected events in RECORD. The heart-attack hazard ratio was 1.13 (95% confidence interval 0.80–1.59), close to the original trial result. It is a second reading of one trial: no independent cohort, and no replacement for the 2007 pooled estimate. What changed was FDA's judgment that particular controls were needed. [1, 5–7]

So the November notice is linked to the rationales for A and L, and to nothing else. B has its own evidence, the boxed warning on the label. [4] The 2014 label is the first we found that prints RECORD's heart-failure counts: 61 of 2,220 participants on Avandia against 29 of 2,227 controls. [7] The file adds a new version of B resting on that statement, and holds the trial's own 2009 report, which the 2011 label cites, as an earlier finding whose day is known only within limits. [4, 5] Deleting every link to RECORD would erase that difference. So would matching by drug name.

[[figure: model]]

**The link that decides the example, and its source.** FDA no longer serves its documents of November 25, 2013. A republished copy of its press release gives the reason that day: "Given these new results, our level of concern is considerably reduced; thus, we are requiring the removal of certain prescribing restrictions." [6] FDA's own letter of May 7, 2014 confirms it: the approved changes are "the changes outlined in the November 25, 2013 letter", and special certification is "no longer necessary to ensure the benefits of the drug outweigh the risks". [7] The file stores each passage on its link, with date and source. A link counts from its notice's day; the file holds no day for when a link became knowable.

**The same notice reaches sister products.** Avandamet and Avandaryl also contain rosiglitazone. Seventeen of the 18 real products point to FDA's substance record for each active ingredient, typed with Biolink's classes. [24] From November 25, 2013 the reasoner marks both products (SameIngredientRevised); on November 24 it proves that no such notice exists for either. It is a flag to look, not a review: the file holds no entries for them.

**How exact is the exact finding?** For A and L it is FDA's stated rationale, a document distinct from the label line. For entries that record what a label says (B, and those on page 5), the finding is the label's own statement, so the link sits close to the line. The file can state that one finding is independent of another; only its invented cases do.

**What remains unknown.** The re-reading cannot rule out an increase in heart-attack risk: its interval runs from 0.80 to 1.59. The file records what FDA decided, and when.

### 4. Remove the future: do the answers hold?

**The claim, stated exactly.** An answer marked known uses only records public and shown by the selected day: take every later record out, let the build rewrite its closing statements, and each such answer about a record still on file is the same. An answer about what was in effect uses every record signed by that day: take out every record dated later, hold a state whose end came later as open, and it too is the same. About a record that arrived later, the whole file may answer only "not yet". Three exceptions. Whether an approval record counts as in effect changes when a later letter corrects it (Enjuvia, page 5). A state takes its days from the approvals it names: had a letter later corrected one, what the state showed before would be lost (no state in the file is so placed). And a file that contradicts itself is refused whole (page 8).

**The test on the real histories, carried in the file.** For each of the 66 real days in the file's answer key a script builds both reduced files and asks again: {{LEAK_SAME}} known and in-effect answers, every one identical. A further {{LEAK_LATER}} answers are about records that had not yet arrived: {{LEAK_LATER_WORDS}}. From the supplied file alone the script runs in about {{LEAK_MINUTES}} minutes.

**Against two simpler graphs.** The file also holds a class that ignores dates: any entry with any notice against it, ever. On the 21 review questions keyed for the three real histories, the dated classes give all 21 expected answers. The undated class gets 7 wrong, each time raising the review before the notice existed. A dated match by drug name, the usual alert, gets 5 wrong: it reopens B, D and G, whose own findings no notice touched. The expected answers are ours.

**Try it without a reasoner.** Run this query on the supplied file. For November 24, 2013 it returns nothing; for November 25 it pairs access and useLimit with notice; for 2020-08-26 two Invokana entries join them, each paired with invBulletin. It is a shortcut: unlike the reasoner, it ignores corrections and the day a notice was shown.

```sparql
PREFIX : <urn:uuid:a30f19d8-01d1-4c3f-8472-50c89c549a76#>
SELECT DISTINCT ?entry ?notice WHERE {
  VALUES ?day { "2013-11-25" }
  ?entry a :Entry ; :entryOn/:isoDay ?e ; :reliesOn ?basis .
  ?basis :publicOn/:isoDay ?b .
  ?notice a :Change ; :publicOn/:isoDay ?p ; :revises ?basis .
  FILTER (?e <= ?day && ?b <= ?day && ?p <= ?day)
}
```

**What is new here, and what is not.** Valid time against record time is established [18], in RDF too [26], as is change over time in OWL [19]. PVLens dates label events from FDA's database [20]; THBKG replays a graph as of any year [21]; ChronoMedKG dates disease courses [23]; G-Prov ties recommendations to evidence [22]. We did not find them joined at the level of one decision: the exact finding an entry rests on, the notice that revises it, up to three days per change, and unknown when the record cannot say. What the ontology adds: the rules travel in one standard file with the data, the answer key and the build program, and a reasoner we did not write applies them.

### 5. Two more histories, in two more orders

**Invokana: in effect first, announced second.** Three entries on canagliflozin and amputation. **C**: the warning sits in a box. **D**: the label warns of an increased risk. **E**: the risk is about twofold, as the 2017 label said. [9] FDA signed the removal of the box on August 18, 2020; Drugs@FDA dates the letter and label August 19; DailyMed published the label August 25. The announcement came on August 26, with two reasons: heart and kidney results showing "significantly enhanced benefit", and an amputation risk that, "while still increased with canagliflozin, is lower than previously described". The new label keeps the warning in section 5.1 and gives event rates in place of "2-fold". [10, 11, 15, 25]

| Aug 2020 | In effect | Shown by then | The file's answer |
|---|---|---|---|
| 17 | Box present | Box. No notice. | C, D and E stand. |
| 18 | Box removed | Box. No notice. | C and E: ChangedUnannounced in effect. Known: nothing to act on yet. |
| 19 to 25 | Box removed | Removal. No notice. | C and E: ShownUnannounced. The shown label has ended what each describes. |
| 26 | Box removed | Removal and notice. | Reopen C and E. D stands. |

For seven days Drugs@FDA showed a change no announcement had named.

**Vivelle-Dot: announced 354 days ahead, shown on four days.** On November 10, 2025, HHS and FDA announced that boxed warnings on menopausal hormone therapy would lose their references to cardiovascular disease, breast cancer and probable dementia. [12] FDA signed this estradiol patch's new label on October 30, 2026. Four sources showed it: an FDA web page of updated products, current as of October 30; FDA's labeling database, November 3; the Drugs@FDA letter date, November 4; DailyMed, November 5. [12, 13, 15, 25] The file keeps three as dated records of the same act and the letter's date in a note; the reasoner counts from the earliest. Entry **F** (those three risks) is AnnouncedAhead for 354 days. Entry **G** (endometrial cancer) is never reopened: the box was narrowed, not removed.

**One announcement, many labels.** FDA's page lists nine updated products, eight of them estrogens. [12] In FDA's labeling database, 5 of 32 menopausal estrogen products show a boxed-warning change signed since the announcement, on two days, 94 and 354 days after it (Enjuvia by its letter). DailyMed trailed: 6 days for Vivelle-Dot, 17 for Minivelle, none for Vivelle by December 31, 2026. [15, 25] The reasoner carries Vivelle-Dot's flag to Minivelle and Vivelle (same estradiol record), not to Enjuvia (another ingredient): it joins by ingredient, not class.

**Where FDA's own records disagree.** For Enjuvia, FDA's labeling database dates the approval November 14, 2025; the signed letter, February 12, 2026, says the application arrived November 21. [14] The file keeps both; the letter corrects the row from February 12, 2026, when both were first shown. Until then the row stood: the one in-effect answer a later record changed.

### 6. From a notice to a committee decision

In a formulary review the deliverable is an addendum to a drug monograph, written when new evidence warrants reconsidering a decision. [17] {{NAME}} prepares the evidence for that addendum. The pharmacy and therapeutics committee keeps authority over local policy.

**Proposed work queue, end of November 25, 2013, from records shown by then**

| Item | What the pharmacist sees | What the record supports |
|---|---|---|
| A · Access controls; L · who may take it | FDA's notice revises the rationale for both. Restricted access has no recorded end. [3, 6] | Draft an addendum. Mark it announced, not yet in effect, until an approval is shown. |
| B · Heart failure | The label carries the warning. No notice revises its rationale. [4] | Keep the warning. Record why the same notice did not reopen it. |
| A notice with no date | A cited communication cannot be found. | Unknown. Ask for the record. |

**Where records come from.** Every finding, notice and approval in the three histories points to a public dated document. A curator adds one row per notice: its day, its document, the finding it revises, and the sentence that justifies the link. The build program, carried in the file, then rewrites the closing statements. It stops on a misspelled property, a record that names no drug, a link between records of different drugs, a circle of corrections, or an entry opened before the state it describes. In our test a notice added by hand with a new day is refused by the reasoner before the rebuild; after it, it reopens the entry it targets from its own day. One added with no day, or an old one, is caught by the file's seal (page 7).

**What would make this fail.** A curator could tie a notice to the wrong finding: the answer would be consistent, about the wrong line. Or miss a notice: the file would then prove "no notice on file", which is only as complete as the curation. The sentence stored on each link lets a second reader check it. None has yet: AI agents curated these records. The file holds no committee decisions: a review closes when a later version of the entry is opened, as A and L did on May 8, 2014 (WaitingByCutoff, then SettledByCutoff). Only an FDA notice opens a review; a label change shown with no notice is flagged (page 5).

**What we have not shown.** Hospitals mostly license their monographs and learn of label changes from vendor alerts. We have no evidence of what these gaps cost a committee. The central idea, tying a notice to one finding, is curated in three histories only: 5 links from 3 notices. What we loaded by script is dates and label sections.

**The pilot we would run.** Six pharmacists, eight historical packets, four per method, balanced. Both groups get the same dated summaries; one also sees the proposed routing and its sources. Primary outcome: a correct decision with a defensible source trace and no citation from the future. Also counted: missed and needless reviews, and time per packet.

### 7. The ontology: rules a reasoner can check

The file is OWL 2 DL in Turtle, with no imports. Mark one day as the Cutoff and HermiT 1.3.8 derives every answer from the axioms. Each question has a class that proves yes and one that proves no; an individual in neither is unknown. It is outside the EL, QL and RL profiles.

| Axiom | In the file | What it enforces |
|---|---|---|
| Three days | functional publicOn, effectiveOn, recordedOn; one selected day | Announced, in effect, shown. Two days of one kind contradict, as do two selected days. A record signed or public after the day is proven not shown. |
| Leak guards | answer classes marked with their view; rules per entry and finding | Which answers use only what was shown by the day. No entry rests on a finding published after it opened. No finding counts before its letter is shown. |
| Intervals | an OWL-Time interval per state; rules per state | No state ends on or before its first day. It begins and ends on the signature day of the approval it names, never on a corrected record. |
| Records | corrects, StandingRecord; rules per record | A corrected record counts until its correction is shown. No approval is shown before it is signed, no notice before it is public or before the finding it revises, none on another drug's finding. |

**The file carries its own test, builder and leak test.** It holds 408 expected answers: 316 on real records and 92 on four invented cases. Of the 408, 14 are unknown. A Python script marks each day, runs HermiT and compares: 408 of 408, in about {{SELFTEST_MINUTES}} minutes. A second script is the build program; run on the supplied file, it writes the same triples. A third removes the future (page 4). They are text values on the ontology header (selfCheck, buildScript, leakTest); the file's first comment extracts them. A seal, a fingerprint of the file's statements, lets each refuse a file changed and not rebuilt. The OWL API's OWL 2 DL profile check passed; HermiT finds the file consistent, with no unsatisfiable class. Twelve planted faults, one per rule, were each refused by the reasoner.

**What the reasoner does not do.** It compares no date strings: the build writes the order of days, closed lists and listing delays as axioms. Two overlapping states on one line show only on a day inside both. State and basis rules compare exact days only. We tested one reasoner.

**Reuse.** OWL-Time gives days, their order and the intervals of states; records, findings and entries are PROV-O entities; drug, study, outcome and finding classes sit under Biolink 4.6.0. [24] Seventeen of 18 real products point through Biolink's has_active_ingredient to FDA's substance record for each ingredient, with RxNorm, ChEBI and MeSH identifiers as exact matches: the join that carries a notice to sister products (pages 3, 5). In all, 92 links go to RxNorm, ChEBI, MeSH, UNII, HPO and ClinicalTrials.gov, each checked against a public copy. It has {{TRIPLES}} triples, 64 classes, 41 properties and 11 annotation properties of its own, and {{INDIVIDUALS}} individuals, 61 of them invented. It is licensed CC BY 4.0.

### 8. Ten kinds of trouble, keyed blind

Chosen histories cannot show what happens when records are late, wrong or missing. So we wrote the rules in plain language, and a script generated 120 invented cases plus 240 copies cut down to what a reader had on one day: 4,360 questions of eight kinds. A separate AI agent, given only the rules and the cases, wrote the answer key and checked 133 answers one by one. The key was committed before any system ran on the cases. First scored run (last two columns: a graph holding only the signed date, and one with no dates):

{{BENCH_TABLE}}

**The tie, plainly.** Another AI agent got the same rules and cases, never the key, and wrote the strongest database program it could. Its 351 lines of SQL, with constraints and triggers, scored 4,360 of 4,360, including all 155 unknowns and all 528 refusals of a self-contradicting file. On accuracy the two cannot be told apart. For scale: giving the commonest answer to each kind of question scores 2,873. The difference is where the rules live: in SQL, a program kept beside the data; in the ontology, statements in the same file, read by a reasoner we did not write.

**Limits.** We wrote the rules and the generator, and the key, the SQL and the ontology were each written by AI models from one company, from one rule text. The score shows that the axioms do what the rules say, not that the rules suit a pharmacy. One rule we would revisit: two corrections of one record both stand unless the second is marked as correcting the first. A file that contradicts itself is refused whole, even on a day before the faulty record arrived; in 24 questions a copy holding only the earlier records answers normally.

**A history we did not choose.** A separate AI agent took the first eligible drug on a fixed list, varenicline, and built its record from FDA letters and labels. Answers were saved before another agent wrote the key. Of 52 decisions the ontology matched 48 and missed no review, as did dated SQL; a graph with no dates matched 24. All four errors trace to one curated link the adjudicator rejected, who also found two FDA documents missing from the register: up to six decisions could change. This edition, run again, gives the same answers on both tests.

### 9. FDA's database, loaded by script and cross-checked

FDA lists safety-related labeling changes approved since January 2016, by product, date and label section. [15] On December 31, 2026 a script loaded it all: 3,295 products, 10,725 approved changes, 28,767 section-level changes. The signed date became the day in effect; the update date, given only for a product's latest change, the day shown. Nothing was curated. The supplied file holds 14 of these products.

| Question | What the records show |
|---|---|
| Do FDA's two databases agree? | For 3,271 of 3,295 latest changes, yes. For 24 they differ, 20 of them by a week or less. One is Enjuvia (page 5). [15] |
| Is a change shown on the day it is signed? | Rarely. For 99% of products the labeling database's update date is later: median 5 days; one in ten, 13 or more. |
| Does a snapshot lose history? | 68% of products changed more than once. For 57% of section-days since 2016, today's snapshot holds a later version. |
| Does the reasoner hold up, with later records removed? | For the {{SCALE_PRODUCTS}} products whose two dates are in order, HermiT answered for each tracked section at up to four days around the latest change: {{SCALE_DECISIONS}} decisions, all matching FDA's dates, {{SCALE_SAME}} identical on a copy holding only what had been shown by then. {{SCALE_UNLISTED}} fall on days when a change was in effect, not yet shown. |

**Limits.** The expected answers come from the same two dates: this shows scale, not accuracy. The update date exists only for the latest change, so 69% of changes have no day shown and cannot be replayed. It omits generics, over-the-counter drugs and FDA's biologics center. Companies may make some changes before FDA approves them. [16]

**Can a graph see a change coming? Two tests, plans fixed first.** A rule: when a product's section changes, flag every product with the same ingredient. Of {{ANT_FLAGS}} flags, {{ANT_PRECISION}}% were followed by that change within a year; unflagged lines, {{ANT_BASE}}%: no lift as planned. (In checking, a like-for-like base gave 1.19, range 1.03 to 1.38; with same-day changes counted, 59.8%; a planned reasoner check was not run.) A small temporal embedding, a vector per product, section and month, {{EMBEDDING}}

**What Phase 2 would deliver** (April to November 2027). By June: the whole database as a public OWL graph, rebuilt weekly, with every date conflict between FDA's two databases flagged and DailyMed's publication day for each label. By August: the challenge's six metrics against the same graph with dates removed and against an embedding split by day shown; each FDA safety communication since 2016 linked by script to the sections it changed, 200 links read by a second reader. By November: a pharmacist's review and the pilot on page 6.

## References

1. [Nissen & Wolski, NEJM 2007](https://www.nejm.org/doi/pdf/10.1056/NEJMoa072761) and [issue record](https://pubmed.ncbi.nlm.nih.gov/17517853/).
2. FDA. Avandia boxed warning, [August](https://www.accessdata.fda.gov/drugsatfda_docs/label/2007/021071s028lbl.pdf) and [November 2007](https://www.accessdata.fda.gov/drugsatfda_docs/label/2007/021071s031lbl.pdf) labels.
3. [GSK filing, September 23, 2010](https://www.sec.gov/Archives/edgar/data/1131399/000119163810001141/gsk201009236k.htm). FDA [approval of May 18, 2011](https://www.accessdata.fda.gov/drugsatfda_docs/appletter/2011/021071s039%2C021410s027%2C021700s011ltr.pdf); program letters of [2011](https://www.accessdata.fda.gov/drugsatfda_docs/appletter/2011/021071s040,021410s029,021700s012ltr.pdf), [2012](https://www.accessdata.fda.gov/drugsatfda_docs/appletter/2012/021071s041,021410s030,021700s013ltr.pdf) and 2013 ([January](https://www.accessdata.fda.gov/drugsatfda_docs/appletter/2013/021071Orig1s044,021410Orig1s032,021700Orig1s015ltr.pdf), [September](https://www.accessdata.fda.gov/drugsatfda_docs/appletter/2013/021071Orig1s045,021410Orig1s034,021700Orig1s016ltr.pdf)); May 2011 notice, [republished](https://prod.rxwiki.com/fda-alerts/avandia-avandamet-and-avandaryl-get-restricted-access).
4. FDA. Avandia February 3, 2011 [letter](https://www.accessdata.fda.gov/drugsatfda_docs/appletter/2011/021071s038,021410s026,021700s010ltr.pdf) and [label](https://www.accessdata.fda.gov/drugsatfda_docs/label/2011/021071s038,021410s026,021700s010lbl.pdf); [May 2011 label](https://www.accessdata.fda.gov/drugsatfda_docs/label/2011/021071s039lbl.pdf).
5. Mahaffey et al., [Am Heart J 2013](https://pubmed.ncbi.nlm.nih.gov/23895806/). [RECORD](https://pubmed.ncbi.nlm.nih.gov/19501900/), Lancet 2009, as the label cites it.
6. FDA press release, November 25, 2013: [republished copy](https://prod.rxwiki.com/fda-alerts/fda-requires-removal-certain-restrictions-diabetes-medication-avandia); FDA's own is gone. Its title: reference 17 of [a 2014 review](https://pmc.ncbi.nlm.nih.gov/articles/PMC4002287/). FDA [letter of March 21, 2014](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2014/021071Orig1s048.pdf), PDF pp. 62–64.
7. FDA. Avandia [May 7, 2014 approval](https://www.accessdata.fda.gov/drugsatfda_docs/appletter/2014/021071Orig1s047%2Cs048%2Cs049ltr.pdf) and [label](https://www.accessdata.fda.gov/drugsatfda_docs/label/2014/021071s047s048s049lbl.pdf).
8. FDA. Avandia [letter of December 16, 2015](https://www.accessdata.fda.gov/drugsatfda_docs/appletter/2015/021071Orig1s050%2C021410Orig1s039%2C021700Orig1s022ltr.pdf).
9. FDA. Invokana [July 25, 2017 approval](https://www.accessdata.fda.gov/drugsatfda_docs/appletter/2017/204042Orig1s026ltr.pdf) and [label](https://www.accessdata.fda.gov/drugsatfda_docs/label/2017/204042s026lbl.pdf).
10. FDA. Invokana [August 18, 2020 approval](https://www.accessdata.fda.gov/drugsatfda_docs/appletter/2020/204042Orig1s034ltr.pdf) and [label](https://www.accessdata.fda.gov/drugsatfda_docs/label/2020/204042s034lbl.pdf).
11. FDA. [Safety communication on canagliflozin](https://www.fda.gov/drugs/drug-safety-and-availability/fda-removes-boxed-warning-about-risk-leg-and-foot-amputations-diabetes-medicine-canagliflozin), August 26, 2020.
12. HHS and FDA. [Hormone therapy announcement](https://www.fda.gov/news-events/press-announcements/hhs-advances-womens-health-removes-misleading-fda-warnings-hormone-replacement-therapy), November 10, 2025; FDA's [list of products](https://www.fda.gov/drugs/drug-safety-and-availability/menopausal-hormone-therapies-updated-prescribing-information).
13. FDA. Vivelle-Dot [2024 label](https://www.accessdata.fda.gov/drugsatfda_docs/label/2024/020538s043lbl.pdf), [October 30, 2026 approval](https://www.accessdata.fda.gov/drugsatfda_docs/appletter/2026/020538Orig1s047ltr.pdf) and [label](https://www.accessdata.fda.gov/drugsatfda_docs/label/2026/020538s047lbl.pdf).
14. FDA. Enjuvia [approval letter, signed February 12, 2026](https://www.accessdata.fda.gov/drugsatfda_docs/appletter/2026/021443Orig1s014ltr.pdf).
15. FDA. [Safety-related Labeling Changes database](https://www.accessdata.fda.gov/scripts/cder/safetylabelingchanges/) and [Drugs@FDA files](https://www.fda.gov/media/89850/download), Dec 2026.
16. FDA. [Safety Labeling Changes: Implementation of Section 505(o)(4)](https://www.fda.gov/media/116594/download). Guidance, 2013.
17. ASHP. [Guidelines on the P&T Committee and the Formulary System](https://academic.oup.com/ajhp/article/78/10/907/6224888), 2021.
18. Chekol and Stuckenschmidt. [Time-Aware Probabilistic Knowledge Graphs](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.TIME.2019.8), TIME 2019.
19. Batsakis et al. [Temporal representation and reasoning in OWL 2](https://journals.sagepub.com/doi/10.3233/SW-160248), Semantic Web, 2016.
20. Painter, Powell and Bate. [PVLens](https://pmc.ncbi.nlm.nih.gov/articles/PMC12919607/). AMIA Annual Symposium, 2025.
21. Siu et al. [THBKG](https://arxiv.org/abs/2608.05982). arXiv 2608.05982, 2026.
22. Seneviratne et al. [Semantically enabling clinical decision support recommendations](https://pmc.ncbi.nlm.nih.gov/articles/PMC10353186/), 2023.
23. Ahmed et al. [ChronoMedKG](https://arxiv.org/abs/2605.22734). arXiv 2605.22734, 2026.
24. W3C [OWL-Time](https://www.w3.org/TR/owl-time/) and [PROV-O](https://www.w3.org/TR/prov-o/). [Biolink Model 4.6.0](https://raw.githubusercontent.com/biolink/biolink-model/v4.6.0/biolink-model.yaml).
25. DailyMed: [Avandia](https://dailymed.nlm.nih.gov/dailymed/archives/index.cfm?query=ec682aec-e98f-41a1-9d21-eb7580ea3a8a&date=), [Avandamet](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e77a8504-b49f-4343-beaf-6e4c2c59ab45), [Avandaryl](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=b019bfc3-5a3b-4b8f-9962-d885447639db), [Invokana](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=b9057d3b-b104-4f09-8a61-c61ef9d4a3f3), [Vivelle-Dot](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=5ccb77f9-d47b-4381-ad5c-5b92524e1c4a), [Minivelle](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=6c5c47ab-28ee-11e1-bfc2-0800200c9a66).
26. Tansel, Wu and Wang, [BiTemporal RDF](https://www.mdpi.com/2227-7390/13/13/2109), Mathematics, 2025. Meijer, [Bi-VAKs](https://repository.tudelft.nl/record/uuid:63aeab75-64a5-4b59-9cb0-241b603bd00d), TU Delft, 2022.

**Statement of AI use.** I, Patrick Durkin, a veteran of the United States Air Force, directed this entry alone, from the first day to the last. AI drafted every section, figure and line of code and ran the analysis; the decisions and the responsibility are mine. I set the rules it worked under: every claim checked at its source, every limit stated, expected answers fixed before each test. I ordered each stage, read its results and decided what came next. By my rule the checks went to separate Claude agents, each given only what its task needed: they chose the outside test drug, wrote the answer keys and a competing SQL program, checked sources and judged drafts. OpenAI ChatGPT (ChatGPT and Codex) checked sources and wrote the first drafts, ontology rules and tests. Anthropic Claude (Opus, then Fable 5.2 with Opus 5.6 and Sonnet agents) chose the case, rechecked the sources, rewrote the ontology, code and text and built the files. No clinician, pharmacist or ontologist has reviewed the entry yet; a pharmacist's review is planned for Phase 2.
