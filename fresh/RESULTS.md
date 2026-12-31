# Fresh-drug test · varenicline · December 31, 2026

Protocol: [SECOND_CASE.md](../SECOND_CASE.md). Order of work, each step committed before the next:
1. A curator agent chose the drug by a fixed list and rule (first eligible of five) and built the register from FDA letters and labels ([SELECTION.md](SELECTION.md)). Commit f61c045.
2. `fresh_case.py` ran every method on that register. First-run outputs: [results_methods.csv](results_methods.csv). Commit 2f5df67, before any key existed.
3. A separate adjudicator agent, shown the entries, documents and notice dates but not the curator's targets or any output, wrote [expected.csv](expected.csv) ([ADJUDICATION.md](ADJUDICATION.md)).

52 decisions: 4 illustrative entries at 13 dates from July 22, 2011 to June 1, 2018. The key marks 24 as needing review.

| Method | Correct of 52 | Missed reviews | Extra reviews |
|---|---:|---:|---:|
| OWL, dated, exact finding (HermiT, ontology v0.9.0) | 48 | 0 | 4 |
| SQL, dated, exact finding | 48 | 0 | 4 |
| SQL, dated, drug and outcome only | 44 | 0 | 8 |
| Exact finding, no dates | 24 | 0 | 28 |
| Never flag | 28 | 24 | 0 |

All four extra reviews come from one notice. On September 19, 2014 FDA narrowed the goal of the REMS. The curator recorded that as revising the entry "a REMS is in effect". The adjudicator ruled it did not, because the REMS still consisted of a Medication Guide and assessments. The system followed its curated link, so it flagged the REMS entry from that day until the REMS ended on December 16, 2016. If the adjudicator's looser reading is used, both dated exact methods score 52 of 52; the adjudicator suggested reporting both. We report 48 as the result.

Limits. Both people in the test were AI agents, not pharmacists. Eight of nine notices share a day with a signed approval, so this case tests targets more than the gap between announcement and approval. The adjudicator found two FDA documents missing from the register (October 24, 2011 and August 12, 2016), which could change up to six decisions. The curator had seen the earlier register's shape. Dated SQL tied the ontology again. No code or record was changed after the key was read.

## Re-run under the final ontology, v1.0.0 (December 31, 2026)

`python fresh_case.py` now writes `results_v1.csv`. It is byte-for-byte identical to the first-run `results_methods.csv` (52 decisions). Every entry on every day was either a proven yes or a proven no; none was unknown.


## Re-run under edition 2.0.0 (December 31, 2026, night)

`python fresh_case.py` now writes `results_v2.csv`. It is identical to `results_v1.csv` and to the first-run `results_methods.csv`: the same 52 decisions, 48 matching the adjudicator's key, no review missed. The register was not touched. The varenicline record is not inside the supplied ontology file, so a judge cannot re-run this test from the submission; the paper says the other tests used code and data outside the submission.

**Re-run under edition 2.1.0 (Dec 31, 2026).** Run again after the ontology changes of edition 2.1.0 (new per-record rules, one class definition corrected). The output files are byte-identical to the ones committed before: no answer changed. This is a repeat, not the first scored run.

**Re-run under edition 2.2.0 (Dec 31, 2026).** Run again after the ontology changes of edition 2.2.0 (a shown day for findings read from labels, six new classes in the known view, five new per-record rules). `results_v2.csv` is byte-identical to the one committed before: the same 52 decisions, 48 matching the key. This is a repeat, not the first scored run.

**Re-run under edition 2.3.0 (Dec 31, 2026).** Run again on a copy of the final 2.3.0 sources. `results_v1.csv` and `results_v2.csv` are byte-identical to the ones committed before: the same 52 decisions. This is a repeat, not a new result.
