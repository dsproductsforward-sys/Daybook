# Strong SQL baseline, second round: notes

Written by Claude Opus 5.6 on December 31, 2026, from `SPEC_v2.md` and `cases_v2.json` only. No key, solver, earlier baseline, ontology or paper was opened. The answers have not been scored.

Run: `python3 sql_strong.py` (Python standard library, SQLite 3.53 used here; it needs 3.38 or later for `->>`). It takes about 0.15 seconds for all 4,360 questions.

## How it works

**Python's part.** It puts each case's JSON text into one table, runs the SQL in order, and writes the CSV. It never reads a date or decides an answer. Cases and days are not looped over; the queries cover all of them at once.

**Dates.** Each date is two columns, the earliest and the latest day it can be. An exact day has both equal. A one-sided limit leaves the other NULL. A missing date leaves both NULL. Against a question day c, `CASE WHEN latest <= c THEN 1 WHEN earliest > c THEN 0 END` gives 1 (by), 0 (after) or NULL (unplaced).

**Unknown.** Those values are SQL truth values, so SQL's own AND, OR and NOT carry "unknown" through the rules. "There exists" is written `1 IN (SELECT truth ...)`: 1 if any row is true, otherwise NULL if any is NULL, otherwise 0, and 0 for an empty set.

**Schema.** Thirteen tables hold the case and its questions (raw text, date values, trials, findings, independent pairs, states, entries, reliances, approvals, notices, corrections, questions, question days), and three hold results (refused rows, rejected files by day, verdicts). All but the rejected-files table, which a query creates, have primary keys and, where they apply, foreign keys.

**Views.** Seven landing views read the JSON as delivered. Nine answer views give each notice, finding, state, approval and entry its truth values on each day, then the rejections and the final answer (one of them only makes the independence listing work both ways).

### Constraint or query?

| Rule | Where enforced | Why |
|---|---|---|
| 1 (two dates), 6 (limits crossed) | CHECK on the date | one row shows the fault |
| 3 (open with an end), 4 (ends before it begins) | CHECK on the state | one row shows the fault |
| 7 (approval also a notice) | CHECK on the approval | one row shows the fault |
| 2, 5, 8 | BEFORE INSERT trigger | the fault lies across two tables |
| 4b, 8b, 9 | view, at question time | they depend on the question day |

A CHECK passes when its result is NULL, which is what these rules want: rule 4 applies only when both days are exact.

A normal database would abort the load at the first bad row. Here the file must still be asked about, so the load uses `INSERT OR IGNORE` and `RAISE(IGNORE)`. The bad row is left out, a final statement compares what arrived with what was taken, and any missing row rejects the file on every day.

The triggers guard inserts only, and rely on parents being loaded first. A live system would add UPDATE triggers.

## Lines of SQL

Blank lines and whole-line comments are left out.

| Part | Lines |
|---|---|
| Schema (tables, constraints, triggers) | 141 |
| Views: landing, reading the JSON | 36 |
| Views: answers | 83 |
| Load statements | 58 |
| Queries (8 question types; `file` 5 lines, the rest 4 each) | 33 |
| **Total** | **351** |

The rules themselves are in the constraints and triggers, the 83 view lines and the 33 query lines. The rest is table layout and loading.

## Hardest rules to express

1. **`supported`.** It nests three "there exists" tests: a finding, an independent partner, and a notice that counts. Each must carry unknown. A plain `EXISTS` returns only true or false and would lose it. `1 IN (SELECT ...)` solves this, but few readers know the idiom.
2. **When a notice counts.** "No correction named and not marked current" must be NULL, while an empty `IN` gives 0. That case needs its own test. Getting it wrong changes 10 real answers from `unknown` to `yes`.
3. **`review` when a finding is not yet public.** The page does not give this as a reason for `no`, so plain three-valued AND would be wrong. `NULLIF(is_public, 0)` turns the false into unknown.
4. **`stale`.** Its `yes` and `no` lists are not each other's opposites when the beginning is unplaced, so it is a CASE, not a formula.
5. **Refusing a file but still answering about it.** Constraints are made to abort, so this needed the refused-rows step above.
6. **Repetition.** SQLite has no user-defined functions in SQL, so the two-column date test is written out nine times.

## What SQL cannot express without procedural code

Nothing. The rule page needs no recursion: a correction of a correction is judged one step at a time.

## Ambiguities and the reading taken

"Real effect" is measured where a variant was run, and otherwise comes from checking the shapes present in the file.

| Point | Reading taken | Real effect |
|---|---|---|
| A correction that is itself later corrected: does it still cancel the first notice? | Yes. The page looks only at the correction's recorded day. | The other reading changes 6 answers (`retr-028`, `retr-032`, `retr-036`) |
| Must a correction be public, or revise the same finding, to cancel a notice? | No. The page names only its recorded day. | 29 of 37 listed corrections revise a different finding; none was found that becomes public after it is recorded |
| `review` when the notice counts, the opened day is unplaced and the finding is after | `unknown`, by the letter, though the entry could not yet have relied on it | None in this file |
| `review` is `no` when all notices are ruled out, even if the opened day is missing | Followed as written | Affects `miss-054` early days |
| Rule 1: are two day names with the same date "different"? | No, dates are compared | None; it never happens |
| Is a bounded day with equal limits an "exact day" for rules 4 and 8? | Treated as exact | None; it never happens |
| Rule 6 for a bounded day no record uses | Still rejects | None; the four unused ones are in order |
| `supported`: must the independent finding f also be one the entry relies on? | No, the page does not ask for it | None; the other reading changes no answer |
| An entry that relies on nothing | `review` and `supported` are `no` once the lists are empty | 3 entries |

Two consequences of the page, not ambiguities. Rule 9 can reject a file on some days and accept it again later (`cont-043`). Rules 4b and 8b never fire in this file, so this round does not test them.

## Checks

- **Second implementation.** I wrote a separate plain-Python checker from the rule page, clause by clause. It is not in the repository and feeds nothing into the answers. It agreed on all 4,360 real questions, and on 392,714 questions over 4,000 random cases built to be harsher than the real ones (bounded and missing dates everywhere, up to three corrections per notice, all eleven rejection rules firing).
- **Limit of that check.** The same author read the same page, so it catches coding slips, not a shared misreading.
- **Hand check.** The 50 questions below were worked from the rule page before looking at the program's answer to them. All 50 matched. They cover all ten categories, cut copies and all eight question types. The author had already seen the overall answer counts and, from the ambiguity test, the answers to `miss-058-q08` and `retr-028-q11`.

## Answer counts

| Type | yes | no | unknown | reject | accept | total |
|---|---|---|---|---|---|---|
| `file` | 0 | 0 | 0 | 153 | 855 | 1008 |
| `review` | 485 | 871 | 89 | 303 | 0 | 1748 |
| `supported` | 26 | 217 | 13 | 32 | 0 | 288 |
| `holds` | 163 | 360 | 21 | 34 | 0 | 578 |
| `unlisted` | 36 | 122 | 10 | 6 | 0 | 174 |
| `stale` | 108 | 69 | 11 | 0 | 0 | 188 |
| `ahead` | 10 | 169 | 9 | 0 | 0 | 188 |
| `silent` | 15 | 171 | 2 | 0 | 0 | 188 |
| **All** | 843 | 1979 | 155 | 528 | 855 | 4360 |

## Hand check

| question | category | day | asks | by hand | file says | why |
|---|---|---|---|---|---|---|
| `ambi-064-q29` | ambiguous dates | 2113-03-01 | file | accept | accept | s1 end limits 02-12 to 03-01 are in order; on 03-01 nothing clashes |
| `ambi-064-q39` | ambiguous dates | 2113-03-07 | holds | no | no | on 03-07 the end is by (its not_after limit 03-01 has passed) |
| `ambi-064-q40` | ambiguous dates | 2113-03-07 | stale | yes | yes | opened 02-05 by, end of s1 by |
| `ambi-064-q06` | ambiguous dates | 2113-02-05 | ahead | no | no | n1 is public 02-12, after 02-05: ruled out, so review is no |
| `ambi-064-q35` | ambiguous dates | 2113-03-01 | silent | no | no | stale is yes, but n1 counts on 03-01, so review is yes |
| `ambi-071-q12` | ambiguous dates | 2114-06-19 | review | no | no | no notice revises f2 |
| `cont-040-q05` | contradictory records | 2108-06-28 | file | reject | reject | rule 4: ends 07-02, begins 07-07, on every day |
| `cont-040-q12` | contradictory records | 2108-07-02 | holds | reject | reject | same file, same day-free fault |
| `cont-041-q10` | contradictory records | 2108-09-29 | file | reject | reject | rule 6: not_after 09-15 is before not_before 10-04 |
| `cont-043-q01` | contradictory records | 2109-01-24 | file | accept | accept | on 01-24 only s1 has begun |
| `cont-043-q06` | contradictory records | 2109-02-01 | file | reject | reject | rule 9: from 02-01 both states on line1 hold |
| `cont-043-q16` | contradictory records | 2109-02-11 | file | accept | accept | s1 ended 02-11, so only s2 holds |
| `dupl-087@d3-q09` | cut copy | 2117-07-05 | supported | reject | reject | rule 5: f1 and f2 share trial t1 and are listed as independent |
| `dela-020@d5-q20` | cut copy | 2104-09-15 | review | yes | yes | e2 opened, f2 public, n2 counts on 09-15 |
| `dela-015-q02` | delayed publication | 2103-09-12 | unlisted | no | no | effective 09-21 is after 09-12 |
| `dela-023-q14` | delayed publication | 2105-04-13 | unlisted | yes | yes | effective 04-04 by, recorded 04-19 after, on 04-13 |
| `dela-023-q22` | delayed publication | 2105-04-19 | unlisted | no | no | recorded 04-19 is by on 04-19 (end of day counts) |
| `dupl-095-q12` | duplicate evidence | 2119-01-28 | supported | no | no | n1 is not public until 02-04, so review is no |
| `expi-098-q04` | expired validity | 2119-08-11 | holds | no | no | s3 begins 08-30, after 08-11 |
| `expi-098-q16` | expired validity | 2119-08-19 | stale | no | no | s1 (08-11 to 08-25) still holds on 08-19 |
| `expi-098-q35` | expired validity | 2119-08-30 | ahead | no | no | review yes, but s1 ended 08-25 |
| `expi-098-q45` | expired validity | 2119-09-03 | silent | no | no | stale yes, but review is yes |
| `expi-101-q52` | expired validity | 2120-03-29 | stale | yes | yes | s1 ended 03-18, before 03-29 |
| `futu-010-q11` | future-information leakage | 2102-10-16 | review | yes | yes | n1 counts from 10-08; asked 10-16 |
| `futu-005-q03` | future-information leakage | 2101-10-10 | review | no | no | n2 is after 10-10 |
| `inde-075-q08` | independent corroboration | 2115-03-23 | supported | no | no | n1 is after 03-23, so review is no |
| `inde-075-q15` | independent corroboration | 2115-04-04 | supported | unknown | unknown | n1 touches f1; n2 (on f2) is unplaced on 04-04, so f2 neither passes nor fails |
| `inde-075-q23` | independent corroboration | 2115-04-17 | supported | no | no | on 04-17 n2 counts too; both findings touched |
| `inde-080-q15` | independent corroboration | 2116-03-10 | supported | yes | yes | f2 untouched, public, independent of f1, which n1 touches on 03-10 |
| `inde-080-q16` | independent corroboration | 2116-03-10 | supported | no | no | e2 relies only on f1, which is touched |
| `inde-080-q23` | independent corroboration | 2116-03-22 | supported | no | no | n1 and n2 both count on 03-22 |
| `miss-053-q04` | missing information | 2110-12-27 | unlisted | no | no | effective day is after |
| `miss-053-q08` | missing information | 2110-12-29 | unlisted | unknown | unknown | effective, recorded date missing |
| `miss-054-q08` | missing information | 2111-03-11 | review | no | no | opened day missing, but the only notice is after 03-11: ruled out |
| `miss-054-q11` | missing information | 2111-03-14 | review | unknown | unknown | notice counts on 03-14, opened day missing |
| `miss-055-q39` | missing information | 2111-06-07 | holds | unknown | unknown | s1 has no end and is not marked open |
| `miss-055-q19` | missing information | 2111-05-19 | stale | unknown | unknown | same missing end: cannot say it ended |
| `miss-055-q20` | missing information | 2111-05-19 | ahead | unknown | unknown | review yes, holds unknown |
| `miss-055-q42` | missing information | 2111-06-07 | silent | no | no | review is yes |
| `miss-058-q08` | missing information | 2111-12-16 | review | unknown | unknown | n1 not current and no correction named: undetermined |
| `regu-117-q57` | regulatory reversals | 2123-05-07 | holds | yes | yes | s2 begun and open |
| `regu-117-q33` | regulatory reversals | 2123-04-15 | unlisted | yes | yes | effective 04-15, recorded 04-23, asked 04-15 |
| `regu-117-q36` | regulatory reversals | 2123-04-15 | silent | yes | yes | s1 ended 04-15; n1 comes 04-23 |
| `regu-117-q17` | regulatory reversals | 2123-04-06 | ahead | no | no | review no on 04-06 |
| `regu-119-q26` | regulatory reversals | 2123-09-06 | ahead | yes | yes | n1 counts 09-06 while s1 runs to 09-11 |
| `regu-119-q18` | regulatory reversals | 2123-08-29 | silent | no | no | s1 holds on 08-29, so stale is no |
| `retr-025-q11` | retrospective corrections | 2105-08-19 | review | yes | yes | n1's correction is recorded 08-21, after 08-19 |
| `retr-028-q11` | retrospective corrections | 2106-03-29 | review | no | no | n1 corrected by n2 on 03-29, although n2 is itself corrected later; n3 not yet recorded |
| `retr-028-q12` | retrospective corrections | 2106-03-29 | review | yes | yes | n2 counts: its correction n3 is recorded 04-05, after 03-29 |
| `retr-035-q11` | retrospective corrections | 2107-07-30 | review | no | no | n1's correction n2 is recorded that day; n3 not until 08-15 |
