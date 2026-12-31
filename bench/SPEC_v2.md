# Ten kinds of trouble, second round · rules for the answer key

Written December 31, 2026, after five mock judges tested the first round and before any case of this round was run on any system. The first round's rules (`SPEC.md`) and key stay frozen as they were. This page replaces them for the second round only. It is the only thing a key-writer or a baseline-writer gets besides `cases_v2.json`. It says nothing about OWL, SQL or any implementation.

What changed from round one, and why: four rules for rejecting a file no longer depend on the question day (a record that contradicts itself is wrong on every day); a record may have several corrections; `supported` now has three answers; states can share a line; an entry can describe a state, with three new questions about that tie; and some cases are cut copies of others.

Every case is **synthetic**: invented records with invented dates in years after 2100. No case describes a real drug.

## What a case holds

- `days`: named exact days, each with an ISO date.
- `bounded`: named days known only within limits. Each has `not_before`, `not_after` or both; each limit names an exact day and is inclusive.
- `trials`: study names.
- `findings`: each has `id`, `public` and optionally `trial`. A finding may also carry `appearances`, the number of dated publications of that same finding. It never changes an answer: repeated appearances of one finding are one finding.
- `entries`: lines of a committee record. Each has `id`, `opened` and `relies_on` (a list of findings). An entry may have `describes`, naming one state whose status the entry writes down.
- `notices`: each has `id`, `public`, `recorded`, `revises` (one finding), `current` (true or false) and `corrected_by`. A correction is a later record of the same notice that replaces a mistaken earlier record. `corrected_by` is `null`, one notice, or a list of notices; what is listed is every correction the file holds for that record. `current` true means the file says the record has no correction. `current` false with `corrected_by` null means the file does not say. Optionally `approval`, naming the approval that carried the notice out; it changes no answer.
- `approvals`: each has `id`, `effective`, `recorded`, and `also_notice` (true if the same record was also filed as a notice).
- `states`: regulatory states. Each has `id`, `begins`, `ends` (or null) and `open` (true means the file says no end has been recorded). A state may have `line`: the one thing whose status it is, such as the box on one label. A line has one status at a time.
- `independent`: pairs of findings listed as coming from separate studies. The listing works both ways.
- `questions`: each has `id`, `day` (always an exact day), `ask` and `about`.

Wherever a date is expected the value is the name of an exact day, the name of a bounded day, `null` (the date is missing), or a list of two exact days (the record carries two dates of that kind).

## Placing a date against the question day

Let c be the question day. End of day counts: a record dated c is available on c.

- An exact day d is **by** if d is on or before c, and **after** if d is later than c.
- A bounded day is **by** if it has a `not_after` limit on or before c. It is **after** if it has a `not_before` limit later than c. Otherwise it is **unplaced**.
- A missing date is **unplaced**.

## Question `file`: is the file usable on day c? Answer `accept` or `reject`

Reject when any of these holds. Only rules 4b, 8b and 9 depend on c.

1. Some record carries two different exact days for one kind of date.
2. A notice is marked `current` and also has a `corrected_by`.
3. A state is marked `open` and also has an end.
4. A state's beginning and end are both exact days, and the end is on or before the beginning.
4b. A state's end is **by** while its beginning is **after**.
5. Two findings of the same trial are listed as independent.
6. A bounded day has both limits, and its `not_after` limit is earlier than its `not_before` limit.
7. An approval is also filed as a notice.
8. An entry's opened day and the public day of a finding it relies on are both exact days, and the finding's public day is later than the entry's opened day. The entry would rest on evidence from its own future.
8b. An entry whose opened day is **by** relies on a finding whose public day is **after**.
9. Two different states with the same `line` would each get `yes` to `holds` on day c.

**If the file is rejected on day c, the answer to every other question in that case on day c is `reject`.**

## Does a notice count on day c?

- It **counts** if its public day is by, its recorded day is by, and either it is marked `current`, or it has one or more corrections and the recorded day of every one of them is after.
- It is **ruled out** if its public day is after, or its recorded day is after, or it has a correction whose recorded day is by.
- Otherwise it is **undetermined**.

## Question `review`, about an entry. Answer `yes`, `no` or `unknown`

- `no` if the entry's opened day is after.
- `yes` if the entry's opened day is by, and it relies on a finding whose public day is by, and a notice that revises that finding counts.
- `no` if every notice that revises any finding the entry relies on is ruled out. This includes the case where there is no such notice.
- Otherwise `unknown`.

## Question `supported`, about an entry. Answer `yes`, `no` or `unknown`

The question is whether a reviewed entry still has an independent basis that no counted notice has touched.

- `yes` if all of these hold. The answer to `review` for this entry on this day is `yes`. The entry relies on a finding g whose public day is by, and every notice that revises g is ruled out (or there is none). And g is listed as independent of a finding f whose public day is by and which is revised by a notice that counts.
- `no` if the answer to `review` is `no`.
- `no` if every finding g the entry relies on fails in at least one of these ways: g's public day is after; or a notice that revises g counts; or every finding f listed as independent of g (there may be none) has a public day that is after, or has only ruled-out notices revising it (or none).
- Otherwise `unknown`.

## Question `holds`, about a state. Answer `yes`, `no` or `unknown`

- `yes` if its beginning is by and either it is marked `open` or its end is after.
- `no` if its end is by, or its beginning is after.
- Otherwise `unknown`.

## Question `unlisted`, about an approval. Answer `yes`, `no` or `unknown`

The question is whether the approval was in effect while its source did not yet show it.

- `yes` if its effective day is by and its recorded day is after.
- `no` if its effective day is after, or its recorded day is by.
- Otherwise `unknown`.

## Three questions about an entry that describes a state

Each is asked only of an entry that has `describes`. Let s be the state it describes.

**`stale`: has the status the entry writes down ended?** Answer `yes`, `no` or `unknown`.

- `yes` if the entry's opened day is by and the end of s is by.
- `no` if the entry's opened day is after; or the answer to `holds` for s is `yes`; or the beginning of s is after.
- Otherwise `unknown`.

**`ahead`: has a counted public notice called the entry into question while the status it writes down is still in force?** Answer `yes`, `no` or `unknown`.

- `yes` if the answer to `review` for the entry is `yes` and the answer to `holds` for s is `yes`.
- `no` if the answer to `review` is `no`, or the answer to `holds` for s is `no`.
- Otherwise `unknown`.

**`silent`: has the status the entry writes down ended, with no counted notice against the entry?** Answer `yes`, `no` or `unknown`.

- `yes` if the answer to `stale` is `yes` and the answer to `review` is `no`.
- `no` if the answer to `stale` is `no`, or the answer to `review` is `yes`.
- Otherwise `unknown`.

## Cut copies

A case whose `category` is `cut copy` is another case (`cut_of`) as it would have stood at the end of one day (`cut_day`): every finding and notice that arrived later has been taken out, a record whose only corrections arrived later is marked `current`, and states and approvals are left out. It carries only the `file`, `review` and `supported` questions for that day. Key it like any other case, from its own records alone.

## Output

One row per question: `question_id,answer`. Answers are lower case.
