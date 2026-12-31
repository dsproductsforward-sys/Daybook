# CHRONOS at scale · FDA's Safety-related Labeling Changes database · December 31, 2026

Source: FDA, [Drug Safety-related Labeling Changes (SrLC) database](https://www.accessdata.fda.gov/scripts/cder/safetylabelingchanges/). Public federal data. Pull time in [PULL.txt](PULL.txt).

## What was pulled
- `pull_srlc.py`: the date search, one request per label section and year (77 requests). It returns one row per product entry with the supplement date and "Database Updated" date of that product's latest change: [srlc.csv](srlc.csv).
- `pull_details.py`: each product's detail page (3,295 requests, none failed). For every approved supplement: its date and the sections and subsections that changed: [srlc_changes.csv](srlc_changes.csv).

## What was measured (`python scale_case.py`, output in [stats.json](stats.json))

| Quantity | Value |
|---|---:|
| Product entries (distinct applications 3,025) | 3,295 |
| Approved changes (product and supplement date) | 10,725 |
| Section-level changes (FDA's eight section headings) | 28,767 |
| Subsection-level items | 25,827 |
| Tracked lines (product and section that changed at least once) | 13,614 |
| Lines a product-level alert would reopen | 52,901 |
| Share of those that had not changed | 45.6% |
| Products with two or more approved changes | 67.9% |
| Lines changed two or more times | 47.4% |
| Snapshot exposure (mean share of days since Jan 1, 2016 before a line's latest change) | 57.1% |
| Latest changes with database update date after the signed date (n = 3,294) | 99.1% |
| Lag in days: quartiles 3, 5, 7; 90th percentile 13; over 30 days 2.8%; maximum 1,349; negative 11; zero 19 | |
| The feed as RDF in CHRONOS terms | 299,065 triples, 72,580 individuals |

## Reasoner run (`python scale_case.py --reason SHARD 4`, then `--merge 4`; [reasoner_all.csv](reasoner_all.csv))
For each of 3,264 products whose latest change has a signed date before its database update date, the product's lines, the approval and the listed changes were added to the final ontology (v0.9.0) and HermiT classified the file at up to four days: the day before and the day of signing, the day before and the day of the database update. 12,793 runs, 53,056 line decisions.

| Method | Matches the feed's own dates | Wrong |
|---|---:|---|
| CHRONOS in HermiT (review by listing date, approval by signed date) | 53,056 of 53,056 | none |
| Dating the change by its approval | 36,323 | 16,733 lines flagged before the database showed them |
| Product-level alert on the listing date | 48,210 | 4,846 unchanged lines flagged |

## Limits
- These are measurements of FDA's feed and a consistency check of the reasoner on real records. The expected answers come from the same dates, so this is not accuracy against an independent key.
- FDA does not define "Database Updated" on the search page, its help text or the two FDA pages describing the database. We read it as the day the database showed the change. It is one value per product, so only each product's latest change has it. Eleven are earlier than the signed date (down to 257 days).
- A product is one SrLC drug-name entry; some share an application, so a change can be counted under more than one entry. The database covers NDAs and BLAs, not generics, and not the Indications or Dosage sections.
- 75 rows whose "section" was text inside a change, not one of FDA's eight headings, were dropped. One product (id 884) has an index date its detail page does not show; one event is dated before 2016.
- "Lines" are label sections, used as stand-ins for monograph lines. No pharmacist reviewed them.

## Independent check
A fresh Sonnet agent, without reading our code, recomputed every row of the first table from the two CSV files with its own script and got the same values. It also compared 12 randomly chosen products against FDA's live pages: all matched on supplement dates and section headings. It found no FDA definition of "Database Updated".

## Re-run under the final ontology, v1.0.0 (December 31, 2026)

`python scale_case.py --reason SHARD 4` for shards 0 to 3, then `python scale_case.py --merge 4`. 380 seconds on four cores. Outputs: `reasoner_all.csv`, `stats.json`.

Each product's latest change now carries two days: signed (in effect) and database-updated (shown). Each day is answered twice: once over the whole module, once over a copy that holds only what the database had shown by that day. That is 25,586 HermiT runs for 3,264 products.

| Check | Result |
|---|---|
| Review flags against the listing-date key | 53,056 of 53,056 |
| Every decision is a proven yes or a proven no (none unknown) | 53,056 of 53,056 |
| "In effect but not yet shown" against the two dates | 53,056 of 53,056; true for 26,004 decisions |
| "Listed 30 days or more after signature" against the two dates | 53,056 of 53,056; 99 products |
| Same answer when every later record is deleted | 53,056 of 53,056 |
| Dating by signature alone | 36,323 match; 16,733 flagged early |

The same caution applies as above: the expected values are computed from the same two dates the reasoner reads, so this shows the axioms compute what was intended at scale. It is not accuracy against an independent key. The 31 products left out have equal dates (19), the update before the signature (11) or no listed change (1).

## Anticipation test (December 31, 2026): no anticipation found

The rule was fixed in [ANTICIPATION_PLAN.md](ANTICIPATION_PLAN.md) and committed (a09d3e7) before `anticipate.py` existed. Run: `python scale/pull_mesh.py SHARD 6` (six shards), `python scale/pull_mesh.py --merge 6`, `python anticipate.py`. Outputs: `anticipation.json`, `anticipation_flags.csv`, `mesh.csv` (1,741 ingredient names looked up at NLM; 1,440 matched a MeSH record, 1,176 carry a pharmacological action).

| | Same ingredient | Same MeSH pharmacological action |
|---|---|---|
| Products with a sibling | 1,749 | 2,062 |
| Flags scored | 5,981 | 50,298 |
| Followed by the same section change within 365 days | 800 (13.4%) | 5,561 (11.1%) |
| Base rate, products with a sibling | 12.9% | 12.4% |
| Lift | 1.03 | 0.89 |

**Reading, as the plan requires.** The planned test found no lift: a label change on one product did not predict the same change on a sibling later. We claim no anticipation. By section the only clear excess was contraindications at ingredient level (41 of 465, 8.8%, against 3.5%); it was not a planned test and is not claimed.

**Independently re-run (December 31, 2026).** A fresh agent re-ran `anticipate.py` (byte-identical output) and recomputed every headline number with its own script: all the same. Its report is [ANTICIPATION_CHECK.md](ANTICIPATION_CHECK.md); its scripts are in `scale/check/`. It also found three things, recorded here as it reported them.

1. *An earlier version of this section was wrong.* It said 82% of sibling lines (and 84% at class level) "had already changed". The numerators were right and the denominators left out unchanged siblings that already had an open flag or were hit twice on one day. Corrected: when a product's section change became visible, 69% of its same-ingredient siblings (31,488 of 45,758) had changed the same section in the year before or the 30 days after, most of them on the same day. At class level it was 38% (300,002 of 787,770). A test that ignores dates can take credit for these. The earlier sentence that a random split "would count those as predictions" overstated it: no random split was run.
2. *The planned base rate is not like for like.* Flags leave out lines that changed in the past year; the planned base keeps them. With the same exclusion on both sides (not planned, found after seeing outcomes) the lift is 1.19 (95% range 1.03 to 1.38) by ingredient and 1.17 (1.08 to 1.25) by class. That is a small excess and exploratory. It is not grounds to claim anticipation, and it means 0.89 should not be read as "siblings are less likely to change".
3. *What a careless test would report (not planned).* If a sibling change signed on the same day is counted as a prediction, the ingredient-level hit rate goes from 13.4% to 59.8% (8,022 of 13,418) and the lift from 1.03 to 4.28; requiring that the sibling was already known the day before, 50.3% and 3.98. At class level the effect is small (16.7%, lift 1.33). Counting only changes signed strictly later inflates almost nothing (13.9%, lift 1.08). So the inflation comes from same-day changes.

**Not done.** The plan also asked for 200 scored flags and 200 unflagged lines to be checked in the ontology. That check was not run; no result is claimed from it. Coverage (6.2% and 38.1% of eligible changes), lead time (median 178 days) and the secondary base rate are in `anticipation.json` and in the check report. The 30-day visibility rule is a convention, because FDA's database keeps an update date only for each product's latest change.


## Re-run under edition 2.0.0 (December 31, 2026, night)

`python scale_case.py --reason i 4` on four shards, then `--merge 4`. Same feed pull, same products, the new ontology.

| Measure | Edition 1.0.0 | Edition 2.0.0 |
|---|---:|---:|
| Products reasoned over | 3,264 | 3,264 |
| Decisions (one tracked line on one day) | 53,056 | 53,056 |
| Match the database's own dates | 53,056 | 53,056 |
| "Known" answers identical on a copy holding only what the database had shown by that day | 53,056 | 53,056 |
| Decisions where the approval was in effect and not yet shown | 26,004 | 26,004 |
| Product-days reasoned (each twice: whole module and cut copy) | 12,793 | 12,793 |

**What the "identical" row compares.** The review answers (yes and no) for every tracked line, and whether the approval counts as both in effect and shown. Those are answers about what was known. "In effect, not yet shown" needs the signed date of a record the database had not shown yet, so it is a looking-back answer and is not part of that comparison. The round-one mock judges were right that the old page 9 blurred this; the new page 9 says it.

**Cross-check against a second FDA database.** [CROSSCHECK.md](CROSSCHECK.md): of 3,295 latest changes, 3,271 carry the approval date Drugs@FDA gives; 24 differ, 20 of them by seven days or less. Of the 99 products listed 30 days or more after approval, Drugs@FDA confirms 98 and contradicts one (Enjuvia). Signed letters were opened for the 99: 93 agree, 4 differ (Enjuvia; two Kuvan entries and Provocholine are 29 days by the letter), 2 could not be checked. Drugs@FDA is not an independent witness of the listing date.

The sibling-prediction test above (no lift) is no longer in the paper: all five round-one judges asked for the row to be cut. The result stands here as a recorded null.

**Re-run under edition 2.1.0 (Dec 31, 2026).** Run again after the ontology changes of edition 2.1.0 (new per-record rules, one class definition corrected). The output files are byte-identical to the ones committed before: no answer changed. This is a repeat, not the first scored run.

**Re-run under edition 2.2.0 (Dec 31, 2026).** Run again on three shards after the ontology changes of edition 2.2.0 (a shown day for findings read from labels, six new classes in the known view, five new per-record rules). `reasoner_all.csv` and `stats.json` are byte-identical to the ones committed before: 53,056 decisions, none changed. This is a repeat, not a new result.

**Re-run under edition 2.3.0 (Dec 31, 2026).** Run again on two shards, on a copy of the final 2.3.0 sources. `reasoner_all.csv` and `stats.json` are byte-identical to the ones committed before: 53,056 decisions, none changed. This is a repeat, not a new result.
