# Menopausal estrogen products: boxed-warning changes since November 10, 2025

Source: `scale/srlc.csv` and `scale/srlc_changes.csv` (pulled 2026-12-31). Per-product rows: `hormone_class.csv`. BW = Boxed Warning.

## Answer
The database lists a Boxed Warning change after the announcement for **5 of 32** menopausal estrogen products: 5 of 22 estrogen-alone, 0 of 10 combinations. The changes fall on 3 dates, 4 to 354 days after November 10, 2025. The 4-day date (Enjuvia) looks wrong; see "Oddities".

## Read this first: the BW code in srlc.csv is not dated
The brief describes `srlc.csv` as one row per product, date and section. It is not. All 3,295 products have exactly one date, their latest change, and the section codes cover every section the product has **ever** had changed. Test: 578 products carry code BW in `srlc.csv`; the same 578 have a Boxed Warning entry on some date in `srlc_changes.csv`; only 192 have one on the latest date.

Counting code BW with a date after the announcement gives 7 of 32. Two of those are false hits: DIVIGEL (its only Boxed Warning entry is 2019-12-12) and BIJUVA (2021-06-22). Both changed on 2026-02-12, but the entry lists no Boxed Warning section. All counts here therefore take the section and date from `srlc_changes.csv`, and `database_updated` from `srlc.csv`. Each of the five changes is the product's latest, so that date applies.

## Rule
Include a product if its active_ingredient contains estradiol (or its acetate, valerate or hemihydrate) or any "estrogens" entry. Exclude ethinyl estradiol, dienogest combinations, elagolix combinations and fluoroestradiol. If a second drug is present, it goes in the combination sub-group.

Three calls need more than the ingredient:
- **FEMHRT** is included by name. Its ingredients match the Loestrin contraceptives.
- **PREMARIN 010402** is "cannot tell". Three applications share the name and ingredient, and the file gives no dosage form or indication. My recollection is that this one is the injection for abnormal uterine bleeding. The label's Indications section would decide it.
- **DELESTROGEN and MENOSTAR** are included by ingredient. From general knowledge, Delestrogen has other uses too and Menostar is for postmenopausal osteoporosis only.

Exclusion reasons also rest on general knowledge of the brands; the file has no indication field. Not counted, no estrogen: OSPHENA, PROMETRIUM.

## Changes on or after 2025-11-10
|drug_name|active_ingredient|application|group|supplement_date|database_updated|days from 2025-11-10|days to update|BW subsection headings|
|---|---|---|---|---|---|---|---|---|
|ENJUVIA|ESTROGENS, CONJUGATED SYNTHETIC B|021443|estrogen-alone|2025-11-14|2026-02-12|4|90|(blank)|
|CENESTIN|ESTROGENS, CONJUGATED SYNTHETIC A|020992|estrogen-alone|2026-02-12|2026-02-12|94|0|(blank)|
|MINIVELLE|ESTRADIOL|203752|estrogen-alone|2026-10-30|2026-11-03|354|4|(blank)|
|VIVELLE|ESTRADIOL|020323|estrogen-alone|2026-10-30|2026-11-06|354|7|(blank)|
|VIVELLE-DOT|ESTRADIOL|020538|estrogen-alone|2026-10-30|2026-11-03|354|4|(blank)|

"(blank)" means the change has a Boxed Warning entry with no subsection heading. None of the five has one to quote.

## Counts by group
|Group|Products|Applications|BW change after|Latest BW change before (date)|No BW change listed|
|---|---|---|---|---|---|
|estrogen-alone|22|21|5|7: DIVIGEL (2019-12-12), ELESTRIN (2020-10-27), ESTRASORB (2024-09-10), ESTROGEL (2021-11-30), EVAMIST (2023-08-03), MENOSTAR (2021-09-30), VAGIFEM (2022-09-29)|10: ALORA, CLIMARA, DELESTROGEN, ESTRADERM, ESTRING, FEMRING, FEMTRACE, IMVEXXY, PREMARIN, PREMARIN|
|combination|10|9|0|4: ANGELIQ (2023-10-02), BIJUVA (2021-06-22), DUAVEE (2022-12-06), FEMHRT (2023-05-18)|6: ACTIVELLA, CLIMARA PRO, COMBIPATCH, PREFEST, PREMPHASE 14/14, PREMPRO|
|cannot tell|1|1|0|0: none|1: PREMARIN|

Together the first two groups hold 32 products under 30 applications (Climara and Menostar share one; Prempro and Premphase share one). 27 of the 32 have no Boxed Warning change after the announcement.

Eight of the 32 have some labeling change after the announcement, on the same three dates: the five above plus DIVIGEL, BIJUVA and ESTRING, whose entries list contraindications and warnings but no Boxed Warning.

## Oddities
- **ENJUVIA.** Its date, 2025-11-14, is 4 days after the announcement, but it was database-updated 2026-02-12, 90 days later. The other four took 0 to 7 days. The update date equals Cenestin's signing date. The two files alone make the date suspect, not wrong.
- **Outside the two files:** existing repo notes (`sources_v11.md`, `scale/CROSSCHECK.md`) record that the signed letter and Drugs@FDA both give 2026-02-12, for an application received November 21, 2025. I did not re-check them. With that date, the result is 2 dates, 94 to 354 days.
- **DIVIGEL, BIJUVA, ESTRING.** The same notes say FDA's own list of updated products includes all three. So 5 is probably an undercount of products whose box changed. One possible reason is that a box deleted outright leaves no Boxed Warning entry. That is a guess, and does not explain Divigel, which should keep an endometrial-cancer box.
- No row used here has `database_updated` earlier than `supplement_date`.

## Limits
- The database lists changes, not current labels. It cannot show what any box says today.
- The entries do not say what changed. Nothing in these files shows that a cardiovascular, breast cancer or dementia warning was removed, or that the announcement caused the change. Timing is the only link.
- Coverage starts in 2016. "No BW change listed" does not mean "no boxed warning".
- Only products in this database count. 32 is not the number of such products on the US market. Every included row is an NDA; no generics appear.

- `database_updated` exists only for each product's latest change.

## Is the one-sentence summary fair?
Not in the form proposed, because "4 days" rests on the Enjuvia date. From the two files alone, this is fair with its caveat:

> "In FDA's safety-labeling-change database as pulled December 31, 2026, 5 of 32 menopausal estrogen products show a boxed-warning change dated after the November 10, 2025 announcement, on 3 different days from 4 to 354 days later; the earliest date (Enjuvia) is doubtful."

If the repo's letter check is accepted, this is better:

> "...5 of 32 ... show a boxed-warning change signed after the announcement, on 2 different days, 94 and 354 days later (Enjuvia's date corrected from FDA's approval letter)."

Either needs two caveats: the count is of listed changes, not of labels now corrected, and at least three more products changed other sections on those days. Do not write "the other 27 still carry the old warning".

## All 32 estrogen-containing ingredient strings
|active_ingredient (as printed)|Products|Verdict|Reason|Names|
|---|---|---|---|---|
|BAZEDOXIFENE ACETATE; ESTROGENS, CONJUGATED|1|combination|estradiol or conjugated estrogens plus a second drug|DUAVEE|
|DESOGESTREL; ETHINYL ESTRADIOL|4|excluded|contraceptive (ethinyl estradiol)|CYCLESSA, DESOGEN, MIRCETTE, ORTHO-CEPT|
|DIENOGEST; ESTRADIOL VALERATE|1|excluded|contraceptive (estradiol valerate/dienogest)|NATAZIA|
|DROSPIRENONE; ESTRADIOL|1|combination|estradiol or conjugated estrogens plus a second drug|ANGELIQ|
|DROSPIRENONE; ETHINYL ESTRADIOL|2|excluded|contraceptive (ethinyl estradiol)|YASMIN, YAZ|
|DROSPIRENONE; ETHINYL ESTRADIOL; LEVOMEFOLATE CALCIUM|2|excluded|contraceptive (ethinyl estradiol)|BEYAZ, SAFYRAL|
|ELAGOLIX SODIUM,ESTRADIOL,NORETHINDRONE ACETATE; ELAGOLIX SODIUM|1|excluded|elagolix add-back product for uterine fibroid bleeding|ORIAHNN (COPACKAGED)|
|ESTRADIOL|14|estrogen-alone|estrogen is the only ingredient|ALORA, CLIMARA, DIVIGEL, ELESTRIN, ESTRADERM, ESTRING, ESTROGEL, EVAMIST, IMVEXXY, MENOSTAR, MINIVELLE, VAGIFEM, VIVELLE, VIVELLE-DOT|
|ESTRADIOL ACETATE|2|estrogen-alone|estrogen is the only ingredient|FEMRING, FEMTRACE|
|ESTRADIOL HEMIHYDRATE|1|estrogen-alone|estrogen is the only ingredient|ESTRASORB|
|ESTRADIOL VALERATE|1|estrogen-alone|estrogen is the only ingredient|DELESTROGEN|
|ESTRADIOL; LEVONORGESTREL|1|combination|estradiol or conjugated estrogens plus a second drug|CLIMARA PRO|
|ESTRADIOL; NORETHINDRONE ACETATE|2|combination|estradiol or conjugated estrogens plus a second drug|ACTIVELLA, COMBIPATCH|
|ESTRADIOL; NORGESTIMATE|1|combination|estradiol or conjugated estrogens plus a second drug|PREFEST|
|ESTRADIOL; PROGESTERONE|1|combination|estradiol or conjugated estrogens plus a second drug|BIJUVA|
|ESTROGENS, CONJUGATED|1|cannot tell|third PREMARIN application; no dosage form or indication in the file|PREMARIN|
|ESTROGENS, CONJUGATED|2|estrogen-alone|estrogen is the only ingredient|PREMARIN, PREMARIN|
|ESTROGENS, CONJUGATED SYNTHETIC A|1|estrogen-alone|estrogen is the only ingredient|CENESTIN|
|ESTROGENS, CONJUGATED SYNTHETIC B|1|estrogen-alone|estrogen is the only ingredient|ENJUVIA|
|ESTROGENS, CONJUGATED; MEDROXYPROGESTERONE ACETATE|2|combination|estradiol or conjugated estrogens plus a second drug|PREMPHASE 14/14, PREMPRO|
|ETHINYL ESTRADIOL|1|excluded|contraceptive (ethinyl estradiol)|LO LOESTRIN FE|
|ETHINYL ESTRADIOL; ETONOGESTREL|1|excluded|contraceptive (ethinyl estradiol)|NUVARING|
|ETHINYL ESTRADIOL; FERROUS FUMARATE; NORETHINDRONE|1|excluded|contraceptive (ethinyl estradiol)|NORQUEST FE|
|ETHINYL ESTRADIOL; LEVONORGESTREL|13|excluded|contraceptive (ethinyl estradiol)|ALESSE, BALCOLTRA, LOSEASONIQUE, LYBREL, NORDETTE-21, NORDETTE-28, QUARTETTE, SEASONALE, SEASONIQUE, TRIPHASIL-21, TRIPHASIL-28, TWIRLA, TYBLUME|
|ETHINYL ESTRADIOL; LEVONORGESTREL; FERROUS FUMARATE|1|excluded|contraceptive (ethinyl estradiol)|LO/OVRAL FE|
|ETHINYL ESTRADIOL; NORELGESTROMIN|1|excluded|contraceptive (ethinyl estradiol)|ORTHO EVRA|
|ETHINYL ESTRADIOL; NORETHINDRONE|12|excluded|contraceptive (ethinyl estradiol)|BREVICON 21-DAY, BREVICON 28-DAY, FEMCON FE, MODICON 28, NORETHINDRONE AND ETHINYL ESTRADIOL AND FERROUS FUMARATE, NORINYL 1+35 21-DAY, NORINYL 1+35 28-DAY, ORTHO-NOVUM 1/35-28, ORTHO-NOVUM 7/7/7-21, ORTHO-NOVUM 7/7/7-28, TRI-NORINYL 21-DAY, TRI-NORINYL 28-DAY|
|ETHINYL ESTRADIOL; NORETHINDRONE ACETATE|1|combination|name (FEMHRT) marks it as hormone therapy; ingredient string alone does not|FEMHRT|
|ETHINYL ESTRADIOL; NORETHINDRONE ACETATE|11|excluded|contraceptive (ethinyl estradiol)|ESTROSTEP 21, ESTROSTEP FE, FEMLYV, LO MINASTRIN FE, LOESTRIN 21 1.5/30, LOESTRIN 21 1/20, LOESTRIN 24 FE, LOESTRIN FE 1.5/30, LOESTRIN FE 1/20, MINASTRIN 24 FE, TAYTULLA|
|ETHINYL ESTRADIOL; NORGESTIMATE|3|excluded|contraceptive (ethinyl estradiol)|ORTHO CYCLEN-21, ORTHO TRI-CYCLEN, ORTHO TRI-CYCLEN LO|
|ETHINYL ESTRADIOL; NORGESTREL|2|excluded|contraceptive (ethinyl estradiol)|LO/OVRAL, LO/OVRAL-28|
|ETHINYL ESTRADIOL; SEGESTERONE ACETATE|1|excluded|contraceptive (ethinyl estradiol)|ANNOVERA|
|ETHINYL ESTRADIOL;NORETHINDRONE; FERROUS FUMARATE|1|excluded|contraceptive (ethinyl estradiol)|NORMINEST FE|
|FLUOROESTRADIOL F-18|1|excluded|imaging agent|CERIANNA|

