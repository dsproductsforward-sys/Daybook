# Adjudication: varenicline answer key

Adjudicator: Claude Opus 5.6 (claude-opus-5-6), one pass, 2026-12-31.
Files read here: entries.csv, documents.csv, notices_for_adjudicator.csv, cutoffs.csv. Nothing else under chronos/ was opened, and no system output was seen.
FDA documents were downloaded and read as text (pdftotext); only the passages relevant to each notice were read closely.

## Standard used
A notice touches a line if the document changes what the line says, or corrects or adds to the evidence for that same statement. A changed number in the trial a line rests on counts, even if the line stays true. A change to a neighbouring attribute (placement, program goal, another outcome) does not.
The key counts the nine listed notices only (see "Outside the nine notices").

## Per notice

| Notice | Day | Touches | Why, and page read |
|---|---|---|---|
| n1 | 2012-01-20 | entryCv | Corrects the trial the line rests on: new peripheral vascular disease or a procedure for it goes from 4 vs. 2 (lbl2011base 5.4, p3) to 5 vs. 2 (lbl2012jan 5.4, p3); ltr2012jan p1 says the supplement is "to correct a discrepancy". |
| n2 | 2012-12-11 | entryCv | Rewrites 5.4 with an adjudicated event table for the same trial, lower mortality on the drug, and a 15-trial meta-analysis that includes it (MACE hazard ratio 1.95, 95% CI 0.79 to 4.82) (lbl2012dec p3; ltr2012dec p1). |
| n3 | 2014-09-19 | entryNps | Adds meta-analyses and four observational studies on neuropsychiatric events to 5.1 (lbl2014sep p2-3; S-036 in ltr2014sep p1). The box stays (lbl2014sep p1), so entryBox is not touched. |
| n4 | 2014-09-19 | none | Narrows the REMS goal and revises the Medication Guide text, but says the modified REMS still "consists of a Medication Guide and a timetable for submission of assessments", same timetable, same assessment plan (ltr2014sep p2-3). |
| n5 | 2015-03-09 | entryNps | Announces and discusses the neuropsychiatric studies, finding no increased risk but with limits that prevent reliable conclusions (dsc2015 p1-2 and Data Summary). Its alcohol and seizure warnings match no line. |
| n6 | 2016-12-16 | entryBox | "Boxed Warning-Removed 12/2016" (lbl2016dec p1). Placement only; the risk stays in 5.1. |
| n7 | 2016-12-16 | entryNps | Adds the large randomized neuropsychiatric safety trial to 5.1 and changes the advice after symptoms to include dose reduction or continued treatment under closer monitoring (lbl2016dec p3-4; ltr2016dec p1). |
| n8 | 2016-12-16 | entryRems | "a REMS is no longer required for Chantix" (ltr2016dec p3). |
| n9 | 2018-06-01 | entryCv | Rewrites 5.5: patients with underlying cardiovascular disease "may be at increased risk"; restates the stable-disease trial and adds MACE results from the safety trial and its extension (lbl2018jun 5.5, p4; S-046 in ltr2018jun p1). |

## Not a real change
- n4 is a real change to the REMS, but not to the statement tracked.
- n5 largely repeats evidence already in the label under n3. It is still an FDA document about this risk; since n3 came first, no answer depends on it.

## Closest call: n4
I answered "no review" because the line states only that a REMS exists and what it consists of, and the letter says neither changed. A looser reading, that any approved REMS modification touches the line, would flip entryRems to "review" at four cutoffs: 2014-09-19, 2015-03-08, 2015-03-09 and 2016-12-15. Worth reporting results both ways.
n1 was easier: the statement survives, but its supporting data were corrected.

## Outside the nine notices
The question asks whether FDA issued *a* document. At least one relevant one is not listed:
- dsc2015, reference 2, cites an FDA Drug Safety Communication on varenicline and neuropsychiatric events published October 24, 2011. By its title it bears on entryNps. I tried one guessed www.fda.gov address (404) and did not read it. If it counts, entryNps could become "review" at five cutoffs: 2012-01-19, 2012-01-20, 2012-12-10, 2012-12-11 and 2014-09-18.
- ltr2016dec p3 mentions a REMS modification approved August 12, 2016. I tried one guessed letter address and got no PDF. Its content is unknown. It could affect only entryRems at 2016-12-15.

I did not search systematically for others. The key is therefore right only relative to the nine notices.

## Limits
- Unresolved rows: none.
- Cited documents that could not be opened: none. dsc2015 was read from the fda.report mirror given in documents.csv. The two 2009 box documents (ltr2009box, lbl2009box) were not opened: no notice cites them and they predate the lines.
- Label dates are approval-letter dates, as documents.csv says; web posting dates were not checked.
- Independence: cutoffs.csv labels some days as "transitions", and the entryCv note in entries.csv says the December 16, 2016 document did not change that rationale. I saw both. The mapping rests on the documents; lbl2016dec 5.5 carries the same trial table and meta-analysis result as lbl2012dec 5.4.

Time spent: under 10 minutes.
