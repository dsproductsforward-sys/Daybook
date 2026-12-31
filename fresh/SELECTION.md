# Fresh case: selection record

Curated December 31, 2026 (UTC) by an AI agent (Claude Opus 5.6) that had not seen the method's outputs. In `chronos/` it read SECOND_CASE.md and the first five lines of transfer/register.csv; it also saw the folder's file names. Those register lines show canagliflozin split into box placement and risk. The task wording suggested the same split, so that part of the mapping is not fully independent.

## Procedure
Fixed candidate order: varenicline, salmeterol combination (Advair), epoetin alfa / ESAs, dronedarone, natalizumab. Rosiglitazone and canagliflozin were excluded in advance. The first candidate meeting all three tests is kept.

## Decision: varenicline (Chantix, NDA 021928), accepted first

| Test | Result |
|---|---|
| (a) Two public, dated FDA decisions opened at source | Met. Eight signed approval letters are used, 2009 to 2018, all at accessdata.fda.gov. |
| (b) More than one outcome or rationale | Met. The July 22, 2011 label has a boxed neuropsychiatric warning and a separate cardiovascular warning (5.4). A REMS was also in force. |
| (c) A later document changes a rationale | Met. The December 16, 2016 label removes the box and rewrites 5.1; the letter of that day ends the REMS. |

Candidates 2 to 5 were not examined, because the first was eligible.

**Baseline:** July 22, 2011. This was a curator's choice: it is the first label opened that has the box and the cardiovascular warning together, with the REMS in force. A 2009 baseline would drop the cardiovascular entry.

## Sources used
URLs, locators and dates are in documents.csv: eight letters, seven enclosed labels and one Drug Safety Communication (March 9, 2015).

Also opened, not in the register:
- Drugs@FDA page for NDA 021928. Its action dates match the signature dates used. https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=021928
- Letters for S-014/017 (2010-04-22), S-023 (2010-12-17), S-018 (2011-02-17), S-024 (2011-06-29), S-025 (2011-11-09), S-030 (2013-02-19, scanned; only the signature page was readable), S-033/034/037 (2014-10-15), S-039/041 (2016-08-12), S-042 (2017-10-16), S-048 (2019-02-22) and S-051 (2025). Most were read in part.
- Labels from 2011 to 2025, compared by script for the box, 5.1 and the cardiovascular section. The 2017 file holds no readable label text.
- FDA approval package for S-040, read in part. Its posting date is unknown, so it is not a dated source. https://www.accessdata.fda.gov/drugsatfda_docs/nda/2016/021928Orig1s040.pdf
- Pfizer's briefing document for the September 14, 2016 advisory meeting (first pages only). It is the sponsor's, not an FDA communication. https://www.fda.gov/media/100511/download
- PubMed record 27116918 (EAGLES trial), online April 22, 2016.

## Could not open
- **Four FDA communications: June 2011 and December 2012 (cardiovascular), October 24, 2011 (neuropsychiatric), December 16, 2016 (box removal).** The first, second and fourth pages returned 404 at www.fda.gov. The October 2011 page was not tried; it is known from the 2015 communication's reference 2. The June 2011, December 2012 and December 2016 dates come from search results or general knowledge, not from an opened page. None is in the register.
- The 2009 public health advisory was not looked for separately. The FDA page for the September 14, 2016 meeting returned 404.
- cacmap.fda.gov is blocked by the network settings. fda.report index pages sit behind a bot check, which was not bypassed.
- The March 2015 communication returned 404 at www.fda.gov. It was read from the fda.report mirror of FDA's PDF.

## Uncertainties for the adjudicator
1. **Missing notices.** The October 2011 and December 2012 communications fall after the baseline. If opened, they could add notices and cutoffs. The December 2012 one may predate or coincide with the label change (n2).
2. **Notices and formal actions mostly coincide.** Eight of nine notices come from an approval letter or its enclosed label, so they share a day with a transition. Only n5 (March 2015) is a notice with no formal action. This limits how well the case tests that distinction.
3. **Public day.** Letter dates are signature dates. Label dates are proxies from the letters. Web posting dates were not evidenced.
4. **Borderline notices.** n1 corrects a count. n4 narrows the REMS goal. n5 adds evidence but FDA drew no reliable conclusion. Their targets are clear; whether each is a revision is a judgment. No target was marked AMBIGUOUS.
5. **n6 and n7 split one label** into placement and risk, following the one-target-per-row rule.
6. **Seizures and alcohol.** The March 2015 communication also covers these. It repeats the September 2014 label rather than revising it, so it has no notice row for them.
7. **REMS changes left out.** Modifications on 2010-04-22, 2011-07-22, 2014-10-15 and 2016-08-12 did not change whether the REMS was in effect.
8. **cvTrial over time.** The trial result stays in every later label opened with readable text. The December 2016 label did not change the cardiovascular rationale; the 2012 and 2018 labels did revise it.
9. **An FDA typing error.** The June 1, 2018 letter gives the submission date as August 2, 2018 on p1 and August 2, 2017 on p3. The signature date was used.
10. **Entries are illustrative.** No real committee wrote them.
11. **Cutoffs before July 22, 2011** predate all entries and should be counted separately, as the protocol says.

## Time
Measured by the system clock: about 5 minutes of agent run time from the first command to the finished CSV files. Steps were not timed separately, and this is not an estimate of human effort.
