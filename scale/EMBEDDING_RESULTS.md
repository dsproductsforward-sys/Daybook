# Temporal embedding test: results

Plan: `scale/EMBEDDING_PLAN.md`, committed (67475f6) before `scale/embedding.py` was written. Run December 31, 2026, numpy only, on the cloud machine (4 cores). Output: `scale/embedding.json`. Nothing in the plan was changed after the first run, and there was one run.

Data: 28,262 dated changes to seven named label sections, 3,295 products, 133 months, from FDA's Safety-related Labeling Changes database as pulled for `scale/` (`srlc_changes.csv`).

Task: given a section and a month, rank the product that changed. Primary measure: the share of held-out changes whose product is ranked in the top ten ("hits at 10"), filtered as the plan says. Baseline: rank products by how many past changes each has in training.

| Arm | Run | Training changes | Test changes | Test changes left out (product never seen in training) | Model, hits at 10 | Model, mean reciprocal rank | Counting, hits at 10 | Counting, mean reciprocal rank | Weight decay chosen | Passes chosen |
|---|---|---|---|---|---|---|---|---|---|---|
| Random 80/20 split | seed 1 | 22,609 | 5,548 | 105 | 44.0% | 0.218 | 2.9% | 0.017 | 0.0001 | 140 |
| Random 80/20 split | seed 2 | 22,609 | 5,513 | 140 | 49.3% | 0.234 | 2.8% | 0.016 | 0.0001 | 45 |
| Random 80/20 split | seed 3 | 22,609 | 5,535 | 118 | 47.4% | 0.220 | 2.7% | 0.016 | 0.0001 | 145 |
| Split by day shown | 2023-01-01 | 18,844 | 1,972 | 472 | 1.7% | 0.016 | 2.2% | 0.017 | 0.0 | 5 |
| Split by day shown | 2024-01-01 | 20,961 | 1,708 | 505 | 1.9% | 0.015 | 3.7% | 0.022 | 0.0001 | 55 |
| Split by day shown | 2025-01-01 | 23,373 | 2,055 | 503 | 1.9% | 0.010 | 2.7% | 0.015 | 0.0001 | 40 |

| Arm | Model, hits at 10 (mean) | Counting, hits at 10 (mean) |
|---|---|---|
| Random 80/20 split (three seeds) | 46.9% | 2.8% |
| Split by day shown (three cutoffs) | 1.9% | 2.8% |

## What it shows

- Split at random, the model looks strong: 46.9% against 2.8% for counting.
- Split by the day shown, with every test month unseen in training, it scores 1.9%, below counting (2.8%) at all three cutoffs.
- A random split puts about four fifths of each month's changes in training, so the model is trained on the months it is tested on. That is true by construction.

## What it does not show

- It does not measure how much of the drop is leakage. The two arms also differ in period, in training size, and in that a later month has no vector of its own (it takes the mean of the last twelve trained month vectors, as the plan says). We report the drop, not its cause.
- It is one small model (32 numbers per product, section and month; a three-way product score), tuned only as the plan allows. A stronger temporal model may do better on the honest split. This says nothing against temporal embeddings in general.
- "Day shown" is the plan's stand-in, the signed date plus 30 days, because FDA's database gives a shown date only for each product's latest change.
- No time-aware rule was added to the model, and the ontology's reasoner played no part in this test.

## Counted afterwards (not in the plan)

`scale/embedding_overlap.py`, written after the results were seen and after the independent check asked for it. An event is one section of one label change, so a random split can hold out one section of a change and train on the others. In the three random splits, 86.1%, 86.3% and 86.8% of the scored test events (mean 86.4%) share their product and signed day with a training event (`scale/embedding_overlap.json`). The random split therefore rewards recalling a change the model has already seen. This is a count, not a measured share of the drop: the other differences between the arms still stand.

## Status

Ours checked, December 31, 2026. A fresh agent (Claude Opus) read `embedding.py` against the plan and the numbers above against `embedding.json`; it did not re-run the training. It found the code follows the plan and found no fault that changes the headline numbers. Three things it asked for, now done:
- the paper said "split by the day shown" without saying the day is a stand-in (signed date plus 30 days); the paper now says so;
- "trains on the months it is tested on" understated the overlap; the count above was added and the paper gives it;
- one detail the plan does not state: while choosing the number of passes, the validation score is read every fifth pass, so the pass count chosen is a multiple of five.
Git shows the plan committed before the script; it cannot show that no earlier draft of the script existed.
