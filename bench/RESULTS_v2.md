# Round two of the synthetic test · edition 2.0.0 · December 31, 2026

**Result.** On its first scored run the ontology answered 4,360 of 4,360 questions as the blind key does. So did a strong SQL program written blind by a separate agent. On accuracy the two cannot be told apart. A graph that keeps only effective dates scored 3,517, and a graph with no dates 2,955.

**What this does and does not show.** We wrote the rules ([SPEC_v2.md](SPEC_v2.md)) and the case generator ([make_cases_v2.py](make_cases_v2.py)). The score shows that the ontology's axioms do what the rules say. It does not show that the rules suit a hospital pharmacy, and it is not a test on real records.

## Order of work (each step committed before the next)

| Step | Who | Commit |
|---|---|---|
| Rules in plain language, generator, 120 cases plus 240 copies cut to one day: 4,360 questions | Claude (top model) | at or before bcab3fe |
| Blind key: [key_solver_v2.py](key_solver_v2.py), [key_v2.csv](key_v2.csv), [KEY_NOTES_v2.md](KEY_NOTES_v2.md). Given the rules and the cases only. 133 answers checked by hand, 133 agree | separate Opus agent | bcab3fe |
| Strong SQL baseline, written blind: [sql_strong.py](sql_strong.py) (351 lines of SQL, with constraints and triggers), [SQL_NOTES_v2.md](SQL_NOTES_v2.md). Given the rules and the cases, never the key | separate Opus agent | 9d15245 |
| Ontology 2.0.0 source, harness and build | Claude | 037eef2 |
| First scored run of every system: [scores_v2.json](scores_v2.json) | script | 1bb17d8 |

Key file sha256: `3a596028abb97239cc125a99c3b49f6710f47073704991c36462d6c23a87f53d`.

**One false start, stated plainly.** The first attempt to run the ontology stopped with a syntax error before it gave any answer: the copies cut to one day have an `@` in their names, which is not allowed in a Turtle name. One line of the harness was changed ([run_v2.py](run_v2.py), `@` written as `_at_`). No rule and no axiom was changed between that attempt and the scored run.

**Two blind readings agree.** The key writer and the SQL writer worked separately from the same rule page. Their answers agree on all 4,360 questions. That is evidence the rule page can be read one way. It is not evidence the rules are right.

## Scores by kind of trouble

| Kind of trouble | Questions | Ontology (HermiT) | Strong SQL, blind | Effective dates only | No dates |
|---|---:|---:|---:|---:|---:|
| Later evidence cited early | 240 | 240 | 240 | 144 | 113 |
| Delayed publication | 288 | 288 | 288 | 213 | 188 |
| Corrections after the fact | 252 | 252 | 252 | 197 | 178 |
| Contradictory records | 264 | 264 | 264 | 20 | 17 |
| Missing information | 264 | 264 | 264 | 200 | 170 |
| Dates only within limits | 308 | 308 | 308 | 215 | 197 |
| Independent corroboration | 288 | 288 | 288 | 280 | 228 |
| Duplicate evidence | 216 | 216 | 216 | 144 | 114 |
| Expired validity | 714 | 714 | 714 | 714 | 506 |
| Regulatory reversals | 798 | 798 | 798 | 768 | 624 |
| Copies cut to one day | 728 | 728 | 728 | 622 | 620 |
| **All** | **4,360** | **4,360** | **4,360** | **3,517** | **2,955** |
| of which the right answer is "unknown" | 155 | 155 | 155 | 0 | 0 |
| of which the file must be refused | 528 | 528 | 528 | 0 | 0 |

## Scores by question

| Question | Asked | Ontology | Strong SQL | Effective dates only | No dates |
|---|---:|---:|---:|---:|---:|
| Is the file usable (no contradiction)? | 1,008 | 1,008 | 1,008 | 855 | 855 |
| Does this entry need review (known view)? | 1,748 | 1,748 | 1,748 | 1,244 | 1,007 |
| Does independent support remain (known view)? | 288 | 288 | 288 | 243 | 223 |
| Is this state in force (in effect)? | 578 | 578 | 578 | 523 | 302 |
| Does the entry describe an ended state (in effect)? | 188 | 188 | 188 | 177 | 108 |
| Announced, not yet in effect? | 188 | 188 | 188 | 173 | 167 |
| In effect, not yet announced (looking back)? | 188 | 188 | 188 | 180 | 171 |
| In effect, not yet shown by the source (looking back)? | 174 | 174 | 174 | 122 | 122 |

Key make-up: no 1,979; accept 855; yes 843; reject 528; unknown 155.

## The copies cut to one day

For 240 case-days the generator also wrote a copy holding only what a reader had by that day: later findings, notices and approvals removed, and every state removed. The same "known" questions were asked of the copy: 728 questions.

- All four systems were scored on them; the ontology and the strong SQL got all 728.
- In 665 of the 728 the key's answer on the copy is the same as on the full case.
- In 63 it differs. In every one of those the full case is a file that contradicts itself and is refused, while the copy answers normally. In 24 the contradiction comes from a record that arrived after the day asked about. In the other 39 it comes from states or approvals, which a cut copy never holds.
- So one sentence in the paper is exact and should stay exact: a file that contradicts itself is refused whole, even on a day before the faulty record arrived. That is the one way a later record changes an earlier answer, and it is by design: the ontology will not answer from a file it has proven inconsistent.

## The SQL tie

The round-one baseline could not say "unknown" and could not refuse a file. Round two removed that handicap: the SQL writer was asked for the strongest program it could write and was free to use constraints, triggers, views and three-valued logic. It matched the key everywhere. In its own notes the SQL writer found nothing on the rule page that SQL cannot express.

What the ontology offers instead of higher accuracy:
1. The rules are statements in the same standard file as the data, and any OWL 2 DL reasoner can apply them. We tested HermiT 1.3.8 only.
2. The file carries its own expected answers (179) and the script that re-derives them.
3. A contradiction among the records is reported by the reasoner without a hand-written check for that case.

## Re-run

From `chronos/`, with Java and the Python packages rdflib and owlready2:

```
python bench/run_v2.py owl 0 1        # the ontology under HermiT; shards allowed: owl i n
python bench/run_v2.py valid; python bench/run_v2.py static
python bench/sql_strong.py
python bench/score_v2.py
```

Round one (edition 1.0.0, 3,029 questions) is in [RESULTS.md](RESULTS.md); its runner `bench/run.py` belongs to the frozen edition in `frozen/v1.0.0/`.

**Re-run under edition 2.1.0 (Dec 31, 2026).** Run again after the ontology changes of edition 2.1.0 (new per-record rules, one class definition corrected). The output files are byte-identical to the ones committed before: no answer changed. This is a repeat, not the first scored run.

**Re-run under edition 2.2.0 (Dec 31, 2026).** Run again after the ontology changes of edition 2.2.0 (a shown day for findings read from labels, six new classes in the known view, five new per-record rules). The output files are byte-identical to the ones committed before: no answer changed. This is a repeat, not the first scored run.

**Re-run under edition 2.3.0 (Dec 31, 2026).** Run again on a copy of the final 2.3.0 sources (two shards) after the ontology changes of edition 2.3.0 (one dated record per source for what was shown, two axioms for a missing day, ingredient records, a review that closes). All 4,360 answers are the same as in the committed answers file. This is a repeat, not the first scored run.
