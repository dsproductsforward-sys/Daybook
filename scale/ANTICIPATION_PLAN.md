# Anticipation test · plan fixed before any outcome was computed

December 31, 2026. Written and committed before the analysis script existed. At this point only the feed totals in [RESULTS.md](RESULTS.md) had been computed. No sibling or class outcome had been looked at. The MeSH lookup (`pull_mesh.py`) was still running and its output had not been read.

## Question
Using only label changes already visible by a given day, can the graph flag a line before FDA signs the same section change for that product?

## Data
`srlc_changes.csv` (every approved change with its sections), `srlc.csv` (active ingredient and application per product entry), `mesh.csv` (NLM MeSH record per ingredient).

## Definitions, fixed
- **Change.** (product entry, signed date d, section s), for FDA's seven named sections. Rows under "Other" are left out.
- **Visible day.** v = d + 30 days, for every change. In the feed 97.2% of latest changes show a database update within 30 days of signing. No actual update date is used.
- **Known product.** A product is known on day x if it has at least one change with visible day on or before x.
- **Ingredient siblings.** Two product entries with the same non-empty active-ingredient text (upper case, trimmed) and different application numbers.
- **Flag.** When a change (A, d, s) becomes visible on day v, every sibling B that is known on v and has no change in section s signed from d − 365 through v gets a flag on line (B, s), opened on v, unless that line already has a flag opened within the previous 365 days. Siblings that changed s in that window are counted as "already changed" and get no flag.
- **Hit.** B has a change in section s signed after v and on or before v + 365.
- **Scored flags.** Flags with v + 365 on or before the last signed date in the data. Later flags are listed as open and not scored.

## Measures
1. **Precision.** Hits divided by scored flags. Also by section.
2. **Base rate, primary.** For each scored flag (B, s, v): among lines (P, s) of products P that are known on v, have at least one ingredient sibling, and carry no open flag on v, the share with a change in s signed in the same window. Averaged over scored flags.
3. **Base rate, secondary.** The same over all known products, with or without siblings.
4. **Coverage.** Among changes signed on or after January 1, 2017 for products that have an ingredient sibling, the share that fell inside an open flag on that line.
5. **Lead time.** For those covered changes, days from the flag's opening to the signed date: quartiles.

## Secondary test, class level
Same rule, with class siblings in place of ingredient siblings: two products whose ingredients share at least one MeSH pharmacological action, are not ingredient siblings, and have different application numbers. A pharmacological action carried by more than 25 distinct ingredients in the feed is ignored as too broad. For a combination product the actions of all components are pooled. Ingredients with no MeSH record take no part.

## Reasoner check
For a random sample (seed 20261231) of 200 scored flags and 200 unflagged lines, build the product group in the ontology and confirm that the OWL class for an anticipated review gives the same answer as the script on the day before v and on v.

## What counts as failure
If precision is not above the primary base rate, we say so and claim no anticipation. Results are reported whichever way they fall. Nothing above is changed after outcomes are seen; any deviation gets a dated amendment here.

## Amendment, December 31, 2026 (after outcomes were seen)
The reasoner check planned above (200 scored flags and 200 unflagged lines confirmed in the ontology) was not run. The independent check (`ANTICIPATION_CHECK.md`) noted its absence. The planned numbers stand on the script and on that check's own second script alone, and the paper says the reasoner check was not run.
