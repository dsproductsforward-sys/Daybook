# SrLC dates checked against Drugs@FDA · December 31, 2026

**Answer.** Of 3,295 products' latest changes, 3,271 (99.3%) carry the approval date Drugs@FDA gives for that supplement and 24 (0.7%) do not. Of the 99 products listed 30 days or more after approval, Drugs@FDA confirms 98 and contradicts one, Enjuvia, whose true lag is 0 days. The lag figures in RESULTS.md barely move. One warning: Drugs@FDA is not an independent witness. For three of the 98, FDA's signed letter carries a later date than both databases, and the lag from that letter is 29 days, not 30 or more.

## Sources
- SrLC: our copy pulled today (`srlc.csv`, `srlc_changes.csv`).
- Drugs@FDA data files: https://www.fda.gov/media/89850/download , served as `dafdat20261229.zip`, 6,140,498 bytes, last-modified December 29, 2026; the tables inside are dated December 28, 2026. FDA's page says "Data Last Updated: December 29nd, 2026".
- sha256 `446c624b484c94581ca5b6fd4f133c5321428979f125438661fa4c5599a78fae`

Re-run: `python -I crosscheck.py drugsatfda.zip`. It writes `crosscheck.csv` (every latest change) and `crosscheck_flags.csv` (the 24 rows not in class A; all are B, there are no D rows).

## What "match" means
The unit is one product and one supplement date. We hold supplement numbers for every change except one latest change (id 884). Only supplements with status "AP" (approved) in `Submissions.txt` count.

| Class | Meaning |
|---|---|
| A | A supplement with that number was approved on exactly that date. If SrLC prints several numbers under one date, at least one must match |
| B | The number is in Drugs@FDA, approved on a different date |
| N | (added by us) The number is absent, but another supplement was approved that day |
| C | No number to match and no approval that day; one within 7 days |
| D | No number to match and no approval within 7 days |
| E | Application not in Drugs@FDA |

A match says two FDA databases agree. It does not say the "Database Updated" date is right; Drugs@FDA cannot test that.

## Counts

| | Total | A | B | N, C, D, E |
|---|---:|---:|---:|---:|
| (i) All changes, product and date | 10,725 | 10,664 | 61 | 0 |
| All changes, distinct application and date | 10,147 | 10,086 | 61 | 0 |
| All changes, distinct application, date and number | 10,705 | 10,643 | 62 | 0 |
| **(ii) Latest change per product** | **3,295** | **3,271** | **24** | **0** |
| of which NDA | 2,907 | 2,888 | 19 | 0 |
| of which BLA | 388 | 383 | 5 | 0 |

- The data files do cover BLAs (494 applications). Every SrLC application was found, so class E is empty.
- One latest A is by date only (id 884, no number held). One A is mixed: Ranexa prints S-34 and S-35 under 08/07/2019. S-34 matches; Drugs@FDA and the signed letter put S-35 on 10/29/2019.
- Size of the 62 disagreements: 53 are 1 to 7 days, one is 29 days (Vuity), and eight are 73 days or more.

The eight large ones (application, number: SrLC date, then Drugs@FDA date):

| Application | SrLC | Drugs@FDA | Days | |
|---|---|---|---:|---|
| 021443 S-14 Enjuvia | 2025-11-14 | 2026-02-12 | 90 | latest |
| 018751 S-25 Spectazole | 2018-06-08 | 2020-01-21 | 592 | latest |
| 761100 S-30 Ontruzant | 2025-02-28 | 2026-04-15 | 411 | latest |
| 021526 S-35 Ranexa | 2019-08-07 | 2019-10-29 | 83 | latest, mixed (above) |
| 050750 S-41 | 2018-11-16 | 2019-05-10 | 175 | earlier change |
| 204326 S-1 | 2016-01-28 | 2016-11-18 | 295 | earlier change |
| 206940 S-1 | 2016-02-11 | 2017-02-02 | 357 | earlier change |
| 209241 S-12 | 2019-05-03 | 2019-07-15 | 73 | earlier change |

For Ontruzant the SrLC number, not the date, looks wrong: Drugs@FDA has S-25 approved on exactly 2025-02-28. For Spectazole and Ontruzant the database update (June 14, 2018 and March 3, 2025) comes before the Drugs@FDA date, so do not compute a lag from Drugs@FDA for them.

## Products listed 30 days or more after approval (99)

| | Products |
|---|---:|
| Confirmed by Drugs@FDA (A) | 98 |
| Contradicted (B) | 1 |
| Unconfirmed (C, D, E) | 0 |

The contradicted one: **Enjuvia**, NDA 021443 S-14. SrLC 11/14/2025; Drugs@FDA and signed letter 02/12/2026; database updated 02/12/2026. Lag 90 days by SrLC, **0 days** by Drugs@FDA.

By Drugs@FDA dates the count is again 99, because Vuity (S-3) would enter at 30 days. Do not use that: its signed letter is dated 04/06/2023 and supports SrLC, giving 1 day. Here Drugs@FDA (03/08/2023) is the one that is off.

**Extra check, the signed letters for all 99** (ours, not independently reviewed):

| Letter's signature date | Products |
|---|---:|
| Same as SrLC | 93 |
| Different | 4: Enjuvia; Kuvan (NDA 022181 S-24 and NDA 205065 S-8); Provocholine (NDA 019193 S-32) |
| No letter to read | 2: sodium chloride 0.9% (NDA 019465 S-55, link returns 404); Cardizem LA (NDA 021392 S-25 and S-28, no link) |

- Kuvan, both entries: both databases say 08/26/2024; the letter was signed 09/05/2024; updated 10/04/2024. Lag 39 days by the databases, **29 by the letter**. https://www.accessdata.fda.gov/drugsatfda_docs/appletter/2024/022181Orig1s024,205065Orig1s008ltr.pdf
- Provocholine: both databases say 06/06/2026; the letter was signed 06/08/2026; updated 07/07/2026. Lag 31 days by the databases, **29 by the letter**. https://www.accessdata.fda.gov/drugsatfda_docs/appletter/2026/019193Orig1s032ltr.pdf

Each of these letters says the approval is effective on the date of the letter. We do not know why the databases differ, or whether an earlier letter existed. So 98 is right against Drugs@FDA; against signed letters the figure is **93 confirmed, 2 not checkable, 4 not supported**. The 99 products are 92 applications: some applications have several entries (five are potassium chloride strengths).

## Lag statistics, class A only

| | RESULTS.md (n = 3,294) | Class A only (n = 3,271) |
|---|---:|---:|
| Database updated later than the supplement date | 99.1% | 99.4% |
| Median lag | 5 days | 5 days |
| Quartiles | 3 and 7 | 3 and 7 |
| 90th percentile | 13 days | 13 days |
| 30 days or more | 99 products | 98 products |
| Same day / update before approval | 19 / 11 | 9 / 11 |
| Maximum | 1,349 days (Accupril) | 1,349 days (the letter agrees with the approval date) |

The conclusion does not change. The share later rises slightly because 10 of the 24 removed rows had a zero lag.

## Letters checked for B rows
Twelve of the 24 B supplements, drawn with seed 20261231. Letter links came from `ApplicationDocs.txt` in the same zip, Drugs@FDA's own link table, not from clicking through each overview page.

| Product | Supplement | SrLC | Drugs@FDA | Letter signed | Supports |
|---|---|---|---|---|---|
| Lo/Ovral-28 | 017802 S-35 | 2022-04-25 | 2022-04-29 | 04/29/2022 | Drugs@FDA |
| Spectazole | 018751 S-25 | 2018-06-08 | 2020-01-21 | 01/21/2020 | Drugs@FDA |
| Cardene SR | 020005 S-14 | 2016-08-26 | 2016-08-29 | 08/29/2016 | Drugs@FDA |
| Enjuvia | 021443 S-14 | 2025-11-14 | 2026-02-12 | 02/12/2026 | Drugs@FDA |
| Methylin | 021475 S-13 | 2025-01-10 | 2025-01-08 | 01/08/2025 | Drugs@FDA |
| Jalyn | 022460 S-11 | 2020-12-28 | 2020-12-29 | 12/29/2020 | Drugs@FDA |
| Ontak | 103767 S-5144 | 2020-02-03 | 2020-02-10 | 02/10/2020 | Drugs@FDA |
| Banzel | 201367 S-8 | 2019-11-29 | 2019-11-28 | 11/28/2019 | Drugs@FDA |
| Carnexiv | 206030 S-2 | 2019-12-13 | 2019-12-12 | 12/12/2019 | Drugs@FDA |
| Udenyca | 761039 S-15 | 2023-12-15 | 2023-12-22 | 12/22/2023 | Drugs@FDA |
| Ontruzant | 761100 S-30 | 2025-02-28 | 2026-04-15 | no letter link | not checkable |
| Tyenne | 761449 S-6 | 2026-05-21 | 2026-05-20 | 05/20/2026 | Drugs@FDA |

Eleven could be read and all eleven support Drugs@FDA. We then read the rest: of all 24, 21 have a readable letter, 20 support Drugs@FDA and one (Vuity) supports SrLC. Vusion, Relpax and Ontruzant S-30 have no letter link.

**Letters for A rows.** A random 120 of the 3,096 A rows with a lag under 30 days and a letter link (same seed): the letter date equals the SrLC date in all 120 (119 read by script, one, Dianeal, by eye). So dates wrong in both databases look uncommon outside the slow group, though 0 of 120 is compatible with up to about 3%. The 90 in the slow-listing table read by script were done the same way; Draximage DTPA was read by eye, and the Prempro/Premphase letter was found at the standard address, not through a link. The letter-reading scripts were scratch work and are not in this repository; `crosscheck.py` reproduces everything else.

## Limits, and what could be unfair to FDA's database
- **Not independent.** Both are FDA databases and may be fed from the same records. The near-perfect agreement shows consistency, not truth; Kuvan and Provocholine show a shared date the letter does not support.
- **Small gaps may not be errors.** A one-to-three-day gap may be a different idea of the date (signed, sent, entered). 53 of 62 are within a week.
- **Several supplements under one date.** We count A if any number matches. This favors SrLC; it hides one case among latest changes (Ranexa S-35).
- **Parts and reissued letters.** Drugs@FDA keeps one status date per supplement. A supplement approved in stages, or a letter corrected later, would look like an error in one source. The files do not tell us which.
- **A wrong number looks like a wrong date.** Ontruzant is probably this.
- **"Database Updated" is untested.** A long lag can mean slow listing, or a later edit to an entry already shown. FDA does not define the field.
- Drugs@FDA was three days older than our SrLC pull; no change was lost to that.


## Which FDA source shows a change first (added for edition 2.1.0)

Re-run: `python -I docdates.py drugsatfda.zip crosscheck.csv`.

Drugs@FDA's `ApplicationDocs` table gives a date for each document (letter, label, review) of a supplement. For each product's latest change we compared the earliest such date with the labeling database's "Database Updated" date.

| Quantity | Value |
|---|---:|
| Latest changes with a Drugs@FDA document date and an update date | 3,286 |
| Earliest document date before the update date | 2,694 (82.0%) |
| Same day | 523 |
| Later | 69 |
| Letter date before the update date | 2,252 of 3,212 (70.1%) |

What this does and does not show. A document date in Drugs@FDA is earlier than the labeling database's update date for about four products in five, so "shown" depends on which FDA source a reader watches. FDA defines neither field. We read each as the day that source showed the change; that is our reading, not FDA's statement.

Used in the three worked histories: the day a signed letter was "shown" is its Drugs@FDA document date (Avandia S-39 2011-05-24, S-44 2013-01-30, S-45 2013-09-19, S-47/48/49 2014-05-08, S-50 2015-12-17; Invokana S-26 2017-07-28, S-34 2020-08-19; Vivelle-Dot S-43 2024-02-16; Enjuvia S-14 2026-02-12). The feed rows keep the labeling database's own update date.
