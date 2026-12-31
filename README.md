# Daybook

*What was known that day, and what was already in effect?*

Daybook is an OWL 2 DL ontology of dated drug-safety records. It ties each line of a drug record to the finding it rests on, and each FDA action to the finding it revises. Mark one day, run a standard reasoner (HermiT), and it answers yes, no or unknown: what the records shown by that day supported, what was in effect, and what was in effect but not yet visible.

This repository holds Patrick Durkin's entry to the NIH "It's About Time" Challenge, Phase 1, and what is needed to re-run its tests. It is not medical advice. No clinician, pharmacist or ontologist has reviewed it yet.

## The two submitted files

| File | What it is |
|---|---|
| `final/Daybook.pdf` | The ten-page paper |
| `final/Daybook.ttl` | The ontology: rules, records, expected answers, and three scripts it carries (self-test, builder, future-removal test) |

## Run it

Needs Python 3.11 or later, Java 11 or later, and the packages in `requirements.txt`.

```
pip install -r requirements.txt
```

**The file's own tests.** The ontology carries its scripts as text. Extract and run them. They take the days one after another, so allow about twenty minutes for the first and half an hour for the second (measured on four cores: seventeen and twenty-two minutes).

```
python extract_scripts.py final/Daybook.ttl out/
python out/selfcheck.py final/Daybook.ttl      # 408 expected answers re-derived on 92 days, 0 differ
python out/leaktest.py final/Daybook.ttl       # 7,799 answers unchanged, 0 moved, with the future removed on 66 days
python out/rebuild.py final/Daybook.ttl out/rebuilt.ttl
```

**The whole build**, which writes both files, re-derives the answers the file carries and recounts the numbers the paper takes from the file. The numbers from the outside tests below are read from their saved result files. It takes about two hours in all.

```
python final_build.py final --selftest    # times the two carried tests; needs a quiet machine
python final_build.py final               # builds the PDF and the ontology and runs every check
python check_profile.py final/Daybook.ttl # OWL 2 DL profile check and HermiT consistency
```

## The tests the paper reports

| Paper | What | Where | Re-run |
|---|---|---|---|
| Page 8 | 120 invented cases, 4,360 questions, answer key written blind | `bench/` (`SPEC_v2.md`, `RESULTS_v2.md`) | `python bench/run_v2.py owl`, `python bench/sql_strong.py`, `python bench/score_v2.py` |
| Page 8 | A history we did not choose (varenicline) | `fresh/` (`SELECTION.md`, `RESULTS.md`) | `python fresh_case.py` |
| Page 9 | FDA's Safety-related Labeling Changes database, 3,295 products | `scale/` (`RESULTS.md`, `CROSSCHECK.md`) | `python scale_case.py --reason 0 1`, then `--merge 1` |
| Page 5 | One announcement, many labels | `scale/HORMONE_CLASS.md` | `python scale/hormone_class.py` |
| Page 9 | Can a graph see a change coming? Two tests, plans fixed first | `scale/ANTICIPATION_PLAN.md`, `scale/EMBEDDING_PLAN.md` and their results | `python anticipate.py`, `python scale/embedding.py`, `python scale/embedding_overlap.py` |

Source checks for the facts in the paper: `FACT_CHECK.md`.

## What this does not show

A database program written blind scored the same 4,360 of 4,360 as the ontology. The invented cases test our own rules. The whole-database run shows scale, not accuracy against an independent key. Every reviewer so far was an AI model.

## Reading the files

- The work was first called CHRONOS, and some scripts and notes still use that name or the folder name `chronos/`.
- `FACT_CHECK.md` cites a few paths under `competition/` and `review/`. Those are private working notes (rehearsals with AI models acting as judges) and are not in this repository.
- The files `scale/srlc.csv`, `srlc_changes.csv`, `crosscheck.csv` and `mesh.csv` are copies of public FDA and NLM data, pulled on the days given in `scale/PULL.txt`. They list every product in FDA's database.

## How it was made

Patrick Durkin directed the work from the first day to the last. AI systems drafted the ontology, the code and the text and ran the analysis under his direction; the paper's last page says which and how.

## Licence

The ontology and the paper: Creative Commons Attribution 4.0 (CC BY 4.0). The code: MIT (see `LICENSE`). The FDA and NLM data files under `scale/` are US government public records.
