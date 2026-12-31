# Notes on the second-round answer key

Key written from `SPEC_v2.md` and `cases_v2.json` only, by Claude Opus 5.6 (model id `claude-opus-5-6`). No other file in the repository was opened. `key_solver_v2.py` writes `key_v2.csv`: 4,360 rows, every question id once, in case-file order.

"Answers affected" below means the number of answers that would change under the other reading, measured by running that reading through the same program. Counts include cut copies.

## (a) Places where the rule page is ambiguous, silent or arguably wrong

### Another reading would change answers

| # | Issue | Reading taken | Answers affected |
|---|---|---|---|
| 1 | **A correction can name a different finding.** "What a case holds" calls a correction "a later record of the same notice". In 29 of the 37 listed corrections the correcting record revises a different finding from the record it corrects. The page does not say what that means. | Literal: each record acts only on the finding in its own `revises`. A correction rules out the mistaken record whichever finding the correction names. This fits a correction that fixes the name of the finding. | 46 `review` answers (11 in cut copies) go `no` to `yes` if only same-finding corrections rule a record out. |
| 2 | **`current` false with no correction listed.** The page says only that "the file does not say". | Literal: with its dates by, such a notice neither counts nor is ruled out, so it is undetermined. | 10 `review` answers (3 in cut copies) go `unknown` to `yes` if it is taken to count. |
| 3 | **An entry with a missing opened day.** The third bullet of `review` says `no` when every relevant notice is ruled out, without asking about the opened day. | Literal: `no` in that case. It also looks right, since no opened day could make the answer `yes`. | 4 `review` answers (1 in a cut copy) go `no` to `unknown` if a missing opened day always gives `unknown`. |
| 4 | **Rule 8 now rejects before the faulty entry exists.** An entry that rests on a later finding rejects the file on every day, including days before the entry was opened. The page says this is intended ("wrong on every day"), so it is not ambiguous. It does use knowledge from after the question day, which may look odd in a leakage test. | Literal: reject on every day. | 24 answers fall on days before the faulty entry's opened day. Rule 8 is the sole ground (with 8b) for 88 answers in full and cut files that would otherwise be accepted. |

### Unclear on the page, but no answer depends on it

| # | Issue | Reading taken |
|---|---|---|
| 5 | **A correction that is itself corrected.** The page does not say whether a mistaken correction still rules out the first record. | Literal: any correction with its recorded day by rules the record out. The other reading (it stops doing so once it is itself corrected) changes 0 answers. |
| 6 | **A correction's public day.** Only its recorded day is tested. | Literal. Also requiring its public day to be by changes 0 answers. |
| 7 | **The finding f in `supported`.** The first bullet does not require the entry to rely on f, although the prose speaks of "a reviewed entry" keeping an independent basis. | Literal: f may be any finding in the case. Requiring the entry to rely on f changes 0 answers. |
| 8 | **Placing a record with two dates.** "Placing a date" gives no rule for a list of two days. | Treated as neither by nor after. Never reached, because rule 1 rejects such a file. |
| 9 | **A bounded day that is both by and after.** Possible when the limits are crossed. | Never reached, because rule 6 rejects such a file. |
| 10 | **Rules 4b and 8b.** Neither is ever the only ground for rejection here. 4b always comes with 4, and 8b with 8. | Both are coded. Removing either changes 0 answers, so this case set does not test them separately. |
| 11 | **An entry that relies on nothing.** In three cut copies (`futu-003@d3`, `futu-009@d3`, `futu-012@d3`) the entry's only finding was cut, leaving `relies_on` empty. The Cut copies section does not say that `relies_on` lists are trimmed. | "Every notice that revises any finding the entry relies on" is true of an empty list, so `review` is `no` (3 answers). The page's "no such notice" clause supports this. |
| 12 | **Partly cut corrections.** The page covers a record "whose only corrections arrived later", but not one with some corrections kept and some cut. In `retr-027@d3`, `retr-031@d5` and `retr-035@d5` the list was shortened and `current` stayed false. | Keyed from the cut copy's own records, as told. |
| 13 | **A later notice left in a cut copy.** The page says every later notice was taken out. `inde-084@d3` still holds n2, whose bounded day cannot be before d4. `cont-041@d3` and `ambi-065@d3` also keep one, but rule 6 rejects both. | Keyed as is. In `inde-084@d3` the notice is ruled out, so removing it would give the same answers. |

Checked and found explicit, so not counted as ambiguities: a state no longer holds on its end day (end "by" includes the day itself), one recorded correction out of several is enough to rule a record out, and `unlisted` with a missing recorded day is `unknown` once the approval is in effect.

## (b) Answer counts

Total: no 1,979; accept 855; yes 843; reject 528; unknown 155.

By question type:

| ask | accept | reject | yes | no | unknown | total |
|---|---|---|---|---|---|---|
| file | 855 | 153 | 0 | 0 | 0 | 1008 |
| review | 0 | 303 | 485 | 871 | 89 | 1748 |
| unlisted | 0 | 6 | 36 | 122 | 10 | 174 |
| holds | 0 | 34 | 163 | 360 | 21 | 578 |
| stale | 0 | 0 | 108 | 69 | 11 | 188 |
| ahead | 0 | 0 | 10 | 169 | 9 | 188 |
| silent | 0 | 0 | 15 | 171 | 2 | 188 |
| supported | 0 | 32 | 26 | 217 | 13 | 288 |

By category:

| cat | accept | reject | yes | no | unknown | total |
|---|---|---|---|---|---|---|
| future-information leakage | 48 | 96 | 29 | 67 | 0 | 240 |
| delayed publication | 72 | 0 | 68 | 148 | 0 | 288 |
| retrospective corrections | 84 | 0 | 76 | 92 | 0 | 252 |
| contradictory records | 4 | 244 | 7 | 9 | 0 | 264 |
| missing information | 72 | 0 | 20 | 108 | 64 | 264 |
| ambiguous dates | 70 | 42 | 33 | 112 | 51 | 308 |
| independent corroboration | 72 | 0 | 58 | 150 | 8 | 288 |
| duplicate evidence | 48 | 72 | 18 | 78 | 0 | 216 |
| expired validity | 84 | 0 | 198 | 432 | 0 | 714 |
| regulatory reversals | 84 | 0 | 186 | 528 | 0 | 798 |
| cut copy | 217 | 74 | 150 | 255 | 32 | 728 |

## (c) Hand check

133 questions were worked by hand from the rule page: 63 drawn at random within every category and question type present, 53 chosen for hard record shapes, and 17 chosen for `supported`. They cover all 11 categories and all 8 question types, including 24 from cut copies, 7 `stale`, 9 `ahead` and 8 `silent`.

The hand answers to the first 116 were written down before the program was first run. The last 17 were worked after that run. By then the overall answer counts had been seen, but not the program's answer to any of those 17 questions.

**Result: 133 of 133 agree. No differences, so nothing in the program was changed.** The same reader wrote the program and did the hand check, so this catches coding slips but not a shared misreading of the page.

| question | day | ask | about | hand | program |
|---|---|---|---|---|---|
| futu-004-q16 | d6 | file | - | accept | same |
| futu-005-q02 | d1 | review | e1 | no | same |
| dela-015-q14 | d4 | unlisted | a1 | no | same |
| dela-019-q17 | d5 | file | - | accept | same |
| dela-024-q04 | d1 | review | e2 | no | same |
| retr-030-q13 | d5 | file | - | accept | same |
| retr-033-q14 | d5 | review | e1 | no | same |
| cont-038-q04 | d2 | file | - | reject | same |
| cont-042-q08 | d2 | unlisted | a1 | reject | same |
| cont-043-q17 | d4 | review | e1 | yes | same |
| cont-044-q24 | d6 | holds | s1 | reject | same |
| cont-048-q08 | d2 | holds | s1 | reject | same |
| miss-053-q06 | d2 | review | e1 | no | same |
| miss-055-q06 | d1 | ahead | e1 | no | same |
| miss-055-q08 | d2 | file | - | accept | same |
| miss-055-q04 | d1 | holds | s1 | unknown | same |
| miss-055-q07 | d1 | silent | e1 | unknown | same |
| miss-055-q05 | d1 | stale | e1 | unknown | same |
| miss-055-q33 | d5 | stale | e1 | unknown | same |
| miss-060-q20 | d5 | unlisted | a1 | unknown | same |
| ambi-061-q05 | d2 | review | e1 | no | same |
| ambi-064-q32 | d5 | holds | s1 | no | same |
| ambi-064-q33 | d5 | stale | e1 | yes | same |
| ambi-065-q19 | d7 | file | - | reject | same |
| ambi-069-q41 | d6 | ahead | e1 | no | same |
| ambi-069-q07 | d1 | silent | e1 | no | same |
| inde-074-q03 | d1 | supported | e1 | no | same |
| inde-077-q24 | d6 | supported | e2 | no | same |
| inde-079-q19 | d5 | supported | e1 | yes | same |
| inde-080-q21 | d6 | file | - | accept | same |
| inde-080-q18 | d5 | review | e1 | yes | same |
| dupl-086-q06 | d2 | supported | e1 | no | same |
| dupl-088-q02 | d1 | review | e1 | no | same |
| dupl-096-q04 | d2 | file | - | reject | same |
| expi-097-q16 | d2 | silent | e1 | no | same |
| expi-097-q22 | d3 | stale | e1 | yes | same |
| expi-099-q19 | d3 | file | - | accept | same |
| expi-100-q02 | d1 | holds | s1 | yes | same |
| expi-100-q62 | d7 | ahead | e1 | no | same |
| expi-102-q24 | d3 | silent | e1 | yes | same |
| expi-104-q34 | d4 | stale | e1 | yes | same |
| expi-106-q07 | d1 | ahead | e1 | no | same |
| expi-106-q45 | d6 | review | e1 | yes | same |
| regu-109-q60 | d7 | unlisted | a1 | no | same |
| regu-110-q60 | d6 | silent | e1 | no | same |
| regu-112-q35 | d4 | review | e1 | yes | same |
| regu-113-q11 | d2 | holds | s1 | yes | same |
| regu-113-q35 | d4 | ahead | e1 | no | same |
| regu-114-q01 | d1 | file | - | accept | same |
| regu-114-q42 | d5 | holds | s1 | no | same |
| regu-115-q44 | d5 | ahead | e1 | no | same |
| regu-119-q45 | d5 | silent | e1 | no | same |
| regu-119-q34 | d4 | stale | e1 | yes | same |
| futu-002@d5-q15 | d5 | review | e2 | no | same |
| dela-014@d5-q20 | d5 | review | e2 | yes | same |
| dela-017@d5-q17 | d5 | file | - | accept | same |
| retr-032@d3-q09 | d3 | review | e2 | no | same |
| cont-045@d3-q09 | d3 | review | e2 | no | same |
| inde-080@d5-q20 | d5 | supported | e2 | no | same |
| dupl-093@d3-q09 | d3 | supported | e1 | reject | same |
| dupl-094@d3-q09 | d3 | supported | e1 | no | same |
| expi-098@d3-q19 | d3 | file | - | accept | same |
| regu-110@d5-q41 | d5 | file | - | accept | same |
| retr-027-q05 | d2 | review | e1 | yes | same |
| retr-027-q08 | d3 | review | e1 | no | same |
| retr-027-q09 | d3 | review | e2 | yes | same |
| retr-027-q11 | d4 | review | e1 | no | same |
| retr-027-q14 | d5 | review | e1 | yes | same |
| retr-028-q11 | d4 | review | e1 | no | same |
| retr-028-q12 | d4 | review | e2 | yes | same |
| retr-028-q14 | d5 | review | e1 | yes | same |
| retr-028-q15 | d5 | review | e2 | no | same |
| retr-031-q08 | d3 | review | e1 | yes | same |
| retr-031-q11 | d4 | review | e1 | no | same |
| retr-031-q20 | d7 | review | e1 | yes | same |
| cont-037-q01 | d1 | file | - | reject | same |
| cont-039-q01 | d1 | file | - | reject | same |
| cont-041-q16 | d6 | file | - | reject | same |
| cont-043-q01 | d1 | file | - | accept | same |
| cont-043-q06 | d2 | file | - | reject | same |
| cont-043-q11 | d3 | file | - | reject | same |
| cont-043-q16 | d4 | file | - | accept | same |
| miss-049-q05 | d2 | review | e1 | no | same |
| miss-049-q08 | d3 | review | e1 | unknown | same |
| miss-050-q05 | d2 | review | e1 | no | same |
| miss-050-q08 | d3 | review | e1 | unknown | same |
| miss-051-q08 | d3 | review | e1 | no | same |
| miss-051-q11 | d4 | review | e1 | unknown | same |
| miss-052-q04 | d1 | holds | s1 | no | same |
| miss-052-q08 | d2 | holds | s1 | unknown | same |
| miss-053-q04 | d1 | unlisted | a1 | no | same |
| miss-053-q08 | d2 | unlisted | a1 | unknown | same |
| miss-054-q08 | d3 | review | e1 | no | same |
| miss-054-q11 | d4 | review | e1 | unknown | same |
| miss-055-q20 | d3 | ahead | e1 | unknown | same |
| miss-055-q21 | d3 | silent | e1 | no | same |
| ambi-061-q08 | d3 | review | e1 | unknown | same |
| ambi-061-q17 | d6 | review | e1 | yes | same |
| ambi-062-q05 | d2 | review | e1 | no | same |
| ambi-062-q20 | d7 | review | e1 | unknown | same |
| ambi-063-q02 | d1 | review | e1 | unknown | same |
| ambi-063-q17 | d6 | review | e1 | yes | same |
| ambi-064-q04 | d1 | holds | s1 | yes | same |
| ambi-064-q11 | d2 | holds | s1 | unknown | same |
| ambi-064-q13 | d2 | ahead | e1 | unknown | same |
| ambi-064-q14 | d2 | silent | e1 | no | same |
| ambi-064-q19 | d3 | stale | e1 | unknown | same |
| ambi-069-q13 | d2 | ahead | e1 | yes | same |
| futu-003-q09 | d3 | file | - | reject | same |
| futu-003@d3-q09 | d3 | file | - | accept | same |
| futu-003@d3-q12 | d3 | review | e3 | no | same |
| retr-028@d5-q14 | d5 | review | e1 | yes | same |
| retr-028@d5-q15 | d5 | review | e2 | no | same |
| miss-054@d3-q08 | d3 | review | e1 | no | same |
| miss-054@d5-q14 | d5 | review | e1 | unknown | same |
| miss-056@d3-q08 | d3 | review | e1 | unknown | same |
| inde-073-q15 | d4 | supported | e1 | yes | same |
| inde-074-q15 | d4 | supported | e1 | yes | same |
| inde-074-q19 | d5 | supported | e1 | no | same |
| inde-075-q07 | d2 | supported | e1 | no | same |
| inde-075-q11 | d3 | supported | e1 | unknown | same |
| inde-075-q20 | d5 | supported | e2 | no | same |
| inde-075-q23 | d6 | supported | e1 | no | same |
| inde-078-q11 | d3 | supported | e1 | unknown | same |
| inde-078-q15 | d4 | supported | e1 | no | same |
| inde-081@d3-q11 | d3 | supported | e1 | unknown | same |
| inde-081@d5-q19 | d5 | supported | e1 | no | same |
| inde-082@d3-q11 | d3 | supported | e1 | no | same |
| inde-082@d5-q19 | d5 | supported | e1 | yes | same |
| inde-083-q23 | d6 | supported | e1 | no | same |
| inde-083@d5-q19 | d5 | supported | e1 | yes | same |
| inde-084@d3-q11 | d3 | supported | e1 | no | same |
| inde-084@d5-q19 | d5 | supported | e1 | unknown | same |

## (d) Separate analysis: cut copies against their full cases

This did not affect the key. Each cut-copy question was paired with the full-case question for the same `cut_of`, day, ask and about. All 728 had a partner.

| | pairs |
|---|---|
| agree | 665 |
| differ | 63 |
| differ, full case says `reject` | 63 |
| differ, anything else | **0** |

There are no differences of the "something else" kind to list.

The 63 by question: `file` reject to accept, 20; `review` reject to `no`, 24; `review` reject to `yes`, 19.

**Only 24 of the 63 come from later records being cut.** The other 39 arise because cut copies leave out all states and approvals, whatever their date, and the contradiction was in one of those.

| Why the full file was rejected | Pairs | Cut copies | Cause |
|---|---|---|---|
| Rule 8 (with 8b): entry rests on a later finding | 12 | `futu-003@d3`, `futu-009@d3`, `futu-012@d3` | later finding cut |
| Rule 1: notice with two public days | 6 | `cont-037@d3`, `cont-045@d3` | later notice cut |
| Rule 2: notice marked current and corrected | 6 | `cont-038@d3`, `cont-046@d3` | later correction cut |
| Rule 3: state open with an end | 12 | `cont-039@d3`, `cont-039@d5`, `cont-047@d3`, `cont-047@d5` | state left out |
| Rule 4 (some with 4b): state ends on or before it begins | 18 | `cont-040@d3`, `cont-040@d5`, `cont-044@d3`, `cont-044@d5`, `cont-048@d3`, `cont-048@d5` | state left out |
| Rule 7: approval also filed as a notice | 6 | `cont-042@d3`, `cont-042@d5` | approval left out |
| Rule 9: two statuses on one line | 3 | `cont-043@d3` | state left out |

So a claim that these differences show the effect of later information would hold for 24 pairs, not 63.
