# Notes on the answer key

Written December 31, 2026 by the independent key-writer (Claude Opus 5.6, `claude-opus-5-6`).

## What was read

Only `SPEC.md` and `cases.json` in this directory. No other file in the repository was opened or searched. One slip: after the key was final, a directory listing of this folder showed the names (not the contents) of `answers_sql.csv`, `answers_static.csv`, `answers_valid.csv`, `make_cases.py` and `run.py`. Nothing in the key changed afterwards. The session had the project's `CLAUDE.md` loaded automatically at start; it contains no rules, answers or systems for this test. No scored system or its output was seen.

`key_solver.py` was written from `SPEC.md` and produces `key.csv` (3029 rows, in the order of `cases.json`).

## Counts

| kind | accept | reject | yes | no | unknown | total |
|---|---|---|---|---|---|---|
| file | 680 | 88 | 0 | 0 | 0 | 768 |
| review | 0 | 160 | 382 | 726 | 64 | 1332 |
| supported | 0 | 24 | 34 | 158 | 0 | 216 |
| holds | 0 | 17 | 159 | 336 | 21 | 533 |
| unlisted | 0 | 12 | 33 | 125 | 10 | 180 |
| all | 680 | 301 | 608 | 1345 | 95 | 3029 |

Days on which each reject rule fired (file questions): rule 1: 12, rule 2: 12, rule 3: 12, rule 4: 5, rule 5: 24, rule 6: 3, rule 7: 12, rule 8: 8. Never two rules at once.

## How it was checked

105 questions were worked by reading the case and applying the rule text, and the answers were written down before being compared with `key.csv`. They cover all ten categories and all five kinds (file 14, review 49, supported 10, holds 22, unlisted 10). All 105 agreed; no solver bug was found. Eight of the 105 were not blind: an earlier diagnostic listing had shown or implied the key's answer (futu-003 q04; miss-054 q02 q05 q08; inde-073 q15; inde-074 q11 q19; regu-109 q04). The same author wrote the solver and did the hand check, so a misreading of the rules shared by both would not show up here. The hand answers (question number, then answer):

- futu-003 01accept 03no 04no 05reject 06reject 10reject 12reject 16reject 17accept 18yes 19yes 20no
- dela-013 02no 10yes 11no 14no 15yes 16no
- retr-025 05no 08yes 09no 11no 12yes
- cont-037 01reject 08reject
- cont-038 10reject
- cont-039 04reject
- cont-040 01accept 04no 05reject 16reject 17accept 18yes 20no
- cont-041 01accept 04accept 06no 07reject 10reject 13accept 15yes
- cont-042 04reject
- miss-049 02no 05no 08unknown 09no
- miss-050 02no 08unknown
- miss-051 05no 08unknown
- miss-052 04no 08unknown
- miss-053 04no 08unknown
- miss-054 02no 05no 08unknown
- ambi-061 02no 08unknown 11unknown 14yes
- ambi-062 05no 08unknown 20unknown
- ambi-063 02unknown 11yes
- ambi-064 04yes 08unknown 20no
- inde-073 02no 03no 11no 14yes 15yes 16no
- inde-074 11yes 19yes 23no
- dupl-085 08yes 09no
- dupl-086 14yes 15no
- dupl-087 01reject 15reject
- expi-097 02yes 03no 12no 13yes 14no 20yes 28no 29yes
- expi-098 14no 18yes
- regu-109 04no 06no 08yes 21yes 22no 24no 28yes
- regu-110 28yes 35no 38no 39yes

A separate script checked that every id, day name and reference in the cases resolves, that question ids are unique, and that the key has the same ids in the same order.

## Ambiguities and the reading chosen

"Affected" means the answer would differ under the other reading named.

1. **Is an `independent` pair two-way?** SPEC calls them "pairs of findings listed as coming from separate studies", then asks whether "g is listed as independent of f". Read as two-way. Every pair is written `[f1, f2]` with the corroborating finding g second, so a one-way reading (g must come first) would turn every `supported` = `yes` into `no`. Affected: 34. inde-073 q15 q19 q23; inde-074 q11 q15 q19; inde-075 q11 q15 q19 q23; inde-076 q11 q15 q19; inde-077 q15 q19 q23; inde-078 q11 q15; inde-079 q15 q19 q23; inde-080 q11 q15 q19; inde-081 q11 q15 q19 q23; inde-082 q15 q19; inde-083 q15 q19 q23; inde-084 q11

2. **A correction that revises a different finding.** SPEC calls a correction a later record "of the same notice", but in all 12 `retr` cases the correcting record names a different finding from the record it corrects. Read literally: `corrected_by` controls the first record, and each record applies to the finding in its own `revises`. If such a link were ignored instead, the affected answers would change. Affected: 50. retr-025 q08 q11 q14 q17 q20; retr-026 q05 q08 q11; retr-027 q08 q11 q14 q17 q20; retr-028 q08 q11 q14 q17; retr-029 q05 q08 q11 q14 q17 q20; retr-030 q05; retr-031 q08 q11 q14 q17 q20; retr-032 q05 q08 q11; retr-033 q05 q08 q11 q14 q17 q20; retr-034 q05 q08 q11 q14 q17; retr-035 q08 q11 q14 q17 q20; retr-036 q08 q11

3. **Files whose dates contradict each other only within a window.** Rules 4 and 6 depend on c, so a state that ends before it begins (cont-040, cont-046) or limits that cross (cont-041, cont-047) are rejected only on days between the two dates, and accepted before and after. SPEC is explicit (these rules are not in its list of rules that ignore c), so this is a surprising result more than an ambiguity. If such files were rejected on every day, these would become `reject`. Affected: 55. cont-040 q01 q02 q03 q04 q17 q18 q19 q20 q21 q22 q23 q24; cont-041 q01 q02 q03 q04 q05 q06 q13 q14 q15 q16 q17 q18; cont-046 q01 q02 q03 q04 q13 q14 q15 q16 q17 q18 q19 q20 q21 q22 q23 q24; cont-047 q01 q02 q03 q07 q08 q09 q10 q11 q12 q13 q14 q15 q16 q17 q18

4. **Entry with a missing opened day.** The third `review` bullet (`no` when every notice is ruled out) does not mention the opened day, so it was applied even when that day is unplaced. The alternative is `unknown`. Affected: 4. miss-054 q02 q05; miss-060 q02 q05

5. **Notice neither current nor corrected.** SPEC's "otherwise" makes it undetermined once its dates are by. The alternative (not current, so it does not count) would give `no`. Affected: 7. miss-051 q08 q11 q14 q17; miss-057 q11 q14 q17

Silent points that affect no answer: how to place a two-day value (rule 1 already rejects the file on every day); a bounded day that is both by and after (rule 6 already rejects); two findings that both lack a trial (none are paired).

## Anything malformed

- `appearances` (value 2) is on finding f1 in all 12 `dupl` cases, but SPEC never defines it. It was ignored. No SPEC rule could use it.
- The 12 cross-finding corrections in item 2 do not fit SPEC's description of a correction.
- The two-day dates, crossed limits, ended-but-open states and similar in `cont` cases look like the intended test material, not errors.
- Otherwise nothing: no broken references, no duplicate ids, no unnamed days, no two day names sharing a date.
