# Independent check of the anticipation test

December 31, 2026. A fresh agent (Claude Opus 5.6) that did not write the plan, the script or the write-up. No existing file was changed.

## Verdict

- **The planned numbers: yes.** The paper can state the headline table as independently re-run. The original script gives byte-identical output, and a second script written from the plan gives the same numbers.
- **The "82% / 84% had already changed" paragraph: no.** The numerators are right, but the denominators left out most of the unchanged siblings. The right figures are **69% and 38%**. Correct this before anyone uses it.
- **"Restricted to what was visible by the day, nothing is left" is too strong.** The planned base rate is stacked slightly against the flags. A like-for-like base (not planned) gives a lift of about 1.2 at both levels. The planned null stands as the planned result; "no signal at all" does not follow from it.

## What was run

1. `anticipate.py` on copies of the three inputs, in a scratch folder. `anticipation.json` and `anticipation_flags.csv` are both byte-identical to the committed files.
2. An own script (`own.py`), written after reading `anticipate.py`, so it is independent in method (a product-by-day matrix per section) but was not written blind. It shares no code with the original.
3. A brute-force loop for the sibling-line counts, and a bootstrap of the lifts.

The scripts are in the session scratch folder `anticheck/` and are not in the repository.

## Headline numbers

| | Same ingredient: committed | Own script | | Same action: committed | Own script | |
|---|---|---|---|---|---|---|
| Products with a sibling | 1,749 | 1,749 | same | 2,062 | 2,062 | same |
| Flags, all | 6,953 | 6,953 | same | 57,953 | 57,953 | same |
| Flags scored | 5,981 | 5,981 | same | 50,298 | 50,298 | same |
| Followed by the same change | 800 | 800 | same | 5,561 | 5,561 | same |
| Precision | 13.4% | 13.38% | same | 11.1% | 11.06% | same |
| Base rate, primary | 12.9% | 12.94% | same | 12.4% | 12.39% | same |
| Base rate, all products | 13.0% | 13.00% | same | 12.5% | 12.47% | same |
| Lift | 1.03 | 1.033 | same | 0.89 | 0.892 | same |
| Changes eligible for coverage | 13,999 | 13,999 | same | 16,364 | 16,364 | same |
| Changes covered | 874 | 874 | same | 6,240 | 6,240 | same |
| Lead days (quartiles) | 87, 178, 267 | 87, 178, 267 | same | 93, 178, 271 | 93, 178, 271 | same |

All fourteen by-section rows are the same. So are the 350 actions used, the 15 too broad, the last signed day (2026-12-22), and the MeSH counts (1,741 / 1,440 / 1,176).

Uncertainty (bootstrap over the flagged product's ingredient, 4,000 draws): ingredient lift 1.03, 95% range 0.89 to 1.20. Class lift 0.89, range 0.83 to 0.96. The class range treats ingredients as independent, so it is probably too narrow.

## Does the code do what the plan says?

Yes for flags, hits, scoring, both base rates, coverage and lead time. The git order supports "plan first": plan 06:30 UTC, script and results 06:57. Git cannot show that no draft existed earlier.

**Departures or gaps**
1. **The planned reasoner check is not on record.** The plan asks for 200 scored flags and 200 unflagged lines checked in the ontology. No script, output or dated amendment for it was found. Do it, or add the amendment.
2. **Results left out of RESULTS.md:** coverage (6.2% and 38.1%), lead time, the secondary base rate and the full section table are only in the JSON. The plan lists them as measures.

**Choices the plan does not fix** (all reasonable)
1. A product is "known" only through the seven named sections. "Other" never counts.
2. 75 change rows with stray text as their section name are dropped.
3. "Has a sibling" means a sibling at any time in the data, not one known on day v.
4. A flag opened on day v counts as open that same day, so its line is out of the base.
5. An action's "distinct ingredients" are single components, not combination texts.
6. A change is counted once per product, day and section; coverage counts are on that basis.
7. If no line qualifies for a base rate, it is set to 0.
8. Ingredient text is matched exactly: 3 ingredient sets appear under two spellings (such as empagliflozin with metformin) and are not joined. 180 products have no ingredient text and take no part.

**Two weaknesses in the plan itself, which the code follows faithfully**
1. **It uses a little unseen information.** A flag is withheld if the sibling changed at any time up to day v, but a change signed in the last 30 days is not visible on v. Using only visible changes gives 823 of 6,112 (13.5%, lift 1.04) and 5,669 of 50,809 (11.2%, lift 0.90). The conclusion does not move.
2. **The base is not like for like.** Flags leave out lines that changed in the past year; the base keeps them, and those lines change more often. With the same exclusion on both sides (**not planned**, found after seeing outcomes):

| | Precision | Planned base, lift | Like-for-like base, lift (95% range) |
|---|---|---|---|
| Same ingredient | 13.4% | 12.9%, 1.03 | 11.2%, **1.19** (1.03 to 1.38) |
| Same action | 11.1% | 12.4%, 0.89 | 9.5%, **1.17** (1.08 to 1.25) |

This is a small excess, and it is exploratory. It is not grounds to claim anticipation. It does mean the 0.89 should not be read as "siblings are less likely to change".

## The after-the-fact description

| | Same ingredient | Same action |
|---|---|---|
| Already changed (numerator) | 31,488: same | 300,002: same |
| Denominator in RESULTS.md | 38,441 | 357,955 |
| All known sibling lines at that moment | **45,758** | **787,770** |
| Share already changed | **68.8%**, not 82% | **38.1%**, not 84% |
| Known non-sibling products, same measure | 24% | 23% |
| Of the numerator, signed the very same day | 26,244 (83%) | 157,432 (52%) |

**Why it differs.** The old denominator is "already changed" plus "new flags opened". It leaves out unchanged siblings that already had an open flag (3,058 and 357,567) and those hit by a second trigger on the same day (4,259 and 72,248).

**What the fraction measures.** Each time a product changes a section, every known sibling is looked at once. The fraction is the share that changed the same section from 365 days before that signing to 30 days after. Big families count many times, and a pair that changes together counts from both sides. It describes moving together. It is not a prediction score.

**"A method scored on a random split would count those as predictions" is an overstatement.** No random split was run. Many of these siblings changed *before* the trigger, so they would count only for a method allowed to use later changes to "predict" earlier ones. Whether a method scores them also depends on the method. "Could be credited with" is fair; "would count" is not.

Suggested wording: "Siblings often move together. When a product's section change became visible, 69% of its same-ingredient siblings (31,488 of 45,758) had changed the same section in the year before or the 30 days after, most of them on the same day. At class level it was 38% (300,002 of 787,770). A test that ignores dates can take credit for these."

## Extra number, NOT planned: dropping the "already visible" rule

Flags open on the day of signing instead of 30 days later. Everything else follows the plan, and each lift uses a planned-style base over the matching window.

| Version | Same ingredient: hits, rate, lift | Same action: hits, rate, lift |
|---|---|---|
| As planned | 800 of 5,981, 13.4%, 1.03 | 5,561 of 50,298, 11.1%, 0.89 |
| A. Sibling change signed strictly after | 870 of 6,266, 13.9%, 1.08 | 5,842 of 52,170, 11.2%, 0.92 |
| B. Same-day changes also count | 8,022 of 13,418, **59.8%, 4.28** | 9,305 of 55,633, 16.7%, 1.33 |
| C. As B, sibling already known the day before | 5,310 of 10,567, **50.3%, 3.98** | 6,997 of 53,173, 13.2%, 1.09 |

- Version A is the literal request, and it inflates almost nothing.
- The inflation comes from **changes signed on the same day**. A careless test that counts them turns a lift of 1.03 into about 4 at ingredient level. At class level the effect is small.
- C is the safer of the two: in B, a product whose first change is that same day enters the test only because it is a hit.
- This is a stand-in for a careless split, not a random split itself.

## What to change before the paper uses this

1. Replace the 82% / 84% paragraph and its random-split sentence.
2. Replace "nothing is left" with "the planned test found no lift", and disclose the base-rate asymmetry.
3. Do the reasoner check or record that it was not done.
4. Replace "Not independently re-run yet" with a link to this file.
