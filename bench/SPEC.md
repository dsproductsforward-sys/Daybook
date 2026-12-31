# Ten kinds of trouble · rules for the answer key

Written December 31, 2026, before any case was generated or any system was run on one. This page is the only thing the key-writer gets besides `cases.json`. It says nothing about OWL, SQL or any implementation.

Every case is **synthetic**: invented records with invented dates in years after 2100. No case describes a real drug.

## What a case holds

- `days`: named exact days, each with an ISO date.
- `bounded`: named days known only within limits. Each has `not_before`, `not_after` or both; each limit names an exact day and is inclusive.
- `trials`: study names.
- `findings`: each has `id`, `public` and optionally `trial`.
- `entries`: lines of a committee record. Each has `id`, `opened` and `relies_on` (a list of findings).
- `notices`: each has `id`, `public`, `recorded`, `revises` (one finding), `current` (true or false) and `corrected_by` (another notice, or null). A correction is a later record of the same notice that replaces a mistaken earlier record. Optionally `approval`, naming the approval that carried it out.
- `approvals`: each has `id`, `effective`, `recorded`, and `also_notice` (true if the same record was also filed as a notice).
- `states`: regulatory states. Each has `id`, `begins`, `ends` (or null) and `open` (true means the file says no end has been recorded).
- `independent`: pairs of findings listed as coming from separate studies.
- `questions`: each has `id`, `day` (always an exact day), `ask` and `about`.

Wherever a date is expected the value is the name of an exact day, the name of a bounded day, `null` (the date is missing), or a list of two exact days (the record carries two dates of that kind).

## Placing a date against the question day

Let c be the question day. End of day counts: a record dated c is available on c.

- An exact day d is **by** if d is on or before c, and **after** if d is later than c.
- A bounded day is **by** if it has a `not_after` limit on or before c. It is **after** if it has a `not_before` limit later than c. Otherwise it is **unplaced**.
- A missing date is **unplaced**.

## Question `file`: is the file usable on day c? Answer `accept` or `reject`

Reject when any of these holds. Rules 1, 2, 3, 5 and 7 do not depend on c.

1. Some record carries two different exact days for one kind of date.
2. A notice is marked `current` and also has a `corrected_by`.
3. A state is marked `open` and also has an end.
4. A state's end is **by** while its beginning is **after**.
5. Two findings of the same trial are listed as independent.
6. A bounded day's `not_after` limit is **by** while its `not_before` limit is **after**.
7. An approval is also filed as a notice.
8. An entry whose opened day is **by** relies on a finding whose public day is **after**. The entry would rest on evidence from its own future.

**If the file is rejected on day c, the answer to every other question in that case on day c is `reject`.**

## Does a notice count on day c?

- It **counts** if its public day is by, its recorded day is by, and either it is marked `current`, or it has a correction whose recorded day is after.
- It is **ruled out** if its public day is after, or its recorded day is after, or it has a correction whose recorded day is by.
- Otherwise it is **undetermined**.

## Question `review`, about an entry. Answer `yes`, `no` or `unknown`

- `no` if the entry's opened day is after.
- `yes` if the entry's opened day is by, and it relies on a finding whose public day is by, and a notice that revises that finding counts.
- `no` if every notice that revises any finding the entry relies on is ruled out. This includes the case where there is no such notice.
- Otherwise `unknown`.

## Question `supported`, about an entry. Answer `yes` or `no`

`yes` if all of these hold; otherwise `no`.

- The answer to `review` for this entry on this day is `yes`.
- The entry relies on a finding g whose public day is by, and every notice that revises g is ruled out (or there is none).
- g is listed as independent of a finding f whose public day is by and which is revised by a notice that counts.

## Question `holds`, about a state. Answer `yes`, `no` or `unknown`

- `yes` if its beginning is by and either it is marked `open` or its end is after.
- `no` if its end is by, or its beginning is after.
- Otherwise `unknown`.

## Question `unlisted`, about an approval. Answer `yes`, `no` or `unknown`

The question is whether the approval was in effect while its source did not yet show it.

- `yes` if its effective day is by and its recorded day is after.
- `no` if its effective day is after, or its recorded day is by.
- Otherwise `unknown`.

## Output

One row per question: `question_id,answer`. Answers are lower case.
