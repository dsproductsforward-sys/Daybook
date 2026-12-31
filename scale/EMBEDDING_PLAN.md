# Temporal embedding test · plan fixed before any model was trained

December 31, 2026. Written and committed before the script existed. No embedding has been trained on this data. What we already know from the anticipation test ([ANTICIPATION_CHECK.md](ANTICIPATION_CHECK.md)): sister products' labels often change on the same day, and rarely afterwards.

## Question
A temporal embedding model can be scored two ways. Split the label changes at random, as benchmark practice commonly does, and it may look good. Split them by the day a reader could have known them, and it may not. How far apart are the two scores on FDA's label-change database, and does the model beat plain counting when the split is honest?

## Data
`srlc_changes.csv`: every approved change with its sections. An event is (product entry, section, signed date) for FDA's seven named sections; rows under "Other" are left out; duplicates count once. The month of an event is the calendar month of its signed date.

## Model, fixed
One vector of 32 numbers for each product, each section and each month. The score of (product, section, month) is the sum over the 32 positions of the three numbers multiplied together (a three-way product, the family of time-aware tensor models). Training: for each event, softmax over all products given its section and month; Adam, step 0.01, batches of 512, at most 150 passes. Start values: normal, scale 0.1, seeded.

Tuning, the same for both arms and never on the test events: weight decay is chosen from 0, 0.0001 and 0.01, and the number of passes by best score on a validation set carved from the arm's own training events in the same way as its test set (below). The model is then trained again on all of the arm's training events with those two settings.

## Two arms
- **Random split.** Events are divided at random: 80% train, 20% test. Validation: a random 10% of the training events. Three seeds (1, 2, 3).
- **Split by the day shown.** Three cutoffs: January 1 of 2023, 2024 and 2025. Train: events visible by the cutoff, where visible means signed date plus 30 days, the convention of the anticipation plan. Test: events signed after the cutoff and within 365 days. Validation: training events signed in the last 365 days before the cutoff; the rest of the training events fit the model. A month after the last trained month has no vector of its own: it takes the average of the last twelve trained months' vectors. Seed 1.

## Task and measures
For each test event, rank the true product among all products that have at least one training event, given the event's section and month. Other products that truly changed that section in that month (in any split) are removed from above it. Test events whose product has no training event are left out and counted.

1. **Hits at 10**: the share of test events whose product is ranked in the first ten. Primary.
2. **Mean reciprocal rank.**
3. **Counting baseline**, on the same test events: products ranked by how many training events they have in that section, ties by all their training events.

Reported per seed and per cutoff, and as the mean of each arm.

## What we will say
Whatever comes out. If the honest split scores as well as the random one, or the model beats counting on the honest split, the paper says so. The two arms differ in more than leakage (their test events are not the same events), and the write-up will say that too. Nothing above is changed after results are seen; any deviation gets a dated amendment here.
