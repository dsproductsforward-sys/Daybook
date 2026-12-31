#!/usr/bin/env python3
"""Answer key for the second round, transcribed rule by rule from SPEC_v2.md.

Reads cases_v2.json, writes key_v2.csv (both beside this file).
Python 3 standard library only. Quoted text in comments is the rule page.
"""
import csv
import json
import os
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))

# The date fields each kind of record has ("What a case holds").
DATE_FIELDS = {
    "findings": ["public"],
    "entries": ["opened"],
    "notices": ["public", "recorded"],
    "approvals": ["effective", "recorded"],
    "states": ["begins", "ends"],
}


# ---------- What a case holds: small look-ups ----------

def day(case, name):
    """The ISO date of a named exact day."""
    return date.fromisoformat(case["days"][name])


def is_exact(case, value):
    return isinstance(value, str) and value in case["days"]


def is_bounded(case, value):
    return isinstance(value, str) and value in case["bounded"]


def by_id(records, wanted):
    for record in records:
        if record["id"] == wanted:
            return record
    raise KeyError(wanted)


def notices_revising(case, finding_id):
    return [n for n in case["notices"] if n["revises"] == finding_id]


def corrections_of(case, notice):
    """corrected_by is null, one notice, or a list of notices."""
    listed = notice["corrected_by"]
    if listed is None:
        return []
    if isinstance(listed, str):
        listed = [listed]
    return [by_id(case["notices"], c) for c in listed]


def listed_independent_of(case, finding_id):
    """'The listing works both ways.'"""
    partners = []
    for a, b in case["independent"]:
        if a == finding_id:
            partners.append(b)
        if b == finding_id:
            partners.append(a)
    return partners


# ---------- Placing a date against the question day ----------

def is_by(case, value, c):
    if is_exact(case, value):               # "by if d is on or before c"
        return day(case, value) <= day(case, c)
    if is_bounded(case, value):             # "by if it has a not_after limit on or before c"
        limit = case["bounded"][value].get("not_after")
        return limit is not None and day(case, limit) <= day(case, c)
    return False                            # missing (or two dates: rule 1 rejects the file)


def is_after(case, value, c):
    if is_exact(case, value):               # "after if d is later than c"
        return day(case, value) > day(case, c)
    if is_bounded(case, value):             # "after if it has a not_before limit later than c"
        limit = case["bounded"][value].get("not_before")
        return limit is not None and day(case, limit) > day(case, c)
    return False                            # missing (or two dates: rule 1 rejects the file)

# A date that is neither by nor after is "unplaced".


# ---------- Question `file` ----------

def reject_reasons(case, c):
    """The set of rule names that reject this file on day c (empty: accept)."""
    reasons = set()

    # 1. "Some record carries two different exact days for one kind of date."
    for kind, fields in DATE_FIELDS.items():
        for record in case[kind]:
            for field in fields:
                value = record[field]
                if isinstance(value, list) and len({day(case, d) for d in value}) > 1:
                    reasons.add("1")

    # 2. "A notice is marked current and also has a corrected_by."
    for n in case["notices"]:
        if n["current"] and corrections_of(case, n):
            reasons.add("2")

    for s in case["states"]:
        # 3. "A state is marked open and also has an end."
        if s["open"] and s["ends"] is not None:
            reasons.add("3")
        # 4. "beginning and end are both exact days, and the end is on or before the beginning."
        if is_exact(case, s["begins"]) and is_exact(case, s["ends"]):
            if day(case, s["ends"]) <= day(case, s["begins"]):
                reasons.add("4")
        # 4b. "A state's end is by while its beginning is after."
        if is_by(case, s["ends"], c) and is_after(case, s["begins"], c):
            reasons.add("4b")

    # 5. "Two findings of the same trial are listed as independent."
    for a, b in case["independent"]:
        trial_a = by_id(case["findings"], a).get("trial")
        trial_b = by_id(case["findings"], b).get("trial")
        if trial_a is not None and trial_a == trial_b:
            reasons.add("5")

    # 6. "A bounded day has both limits, and its not_after limit is earlier than its not_before."
    for limits in case["bounded"].values():
        low, high = limits.get("not_before"), limits.get("not_after")
        if low is not None and high is not None and day(case, high) < day(case, low):
            reasons.add("6")

    # 7. "An approval is also filed as a notice."
    for a in case["approvals"]:
        if a["also_notice"]:
            reasons.add("7")

    for e in case["entries"]:
        for finding_id in e["relies_on"]:
            f = by_id(case["findings"], finding_id)
            # 8. both exact, "and the finding's public day is later than the entry's opened day."
            if is_exact(case, e["opened"]) and is_exact(case, f["public"]):
                if day(case, f["public"]) > day(case, e["opened"]):
                    reasons.add("8")
            # 8b. "An entry whose opened day is by relies on a finding whose public day is after."
            if is_by(case, e["opened"], c) and is_after(case, f["public"], c):
                reasons.add("8b")

    # 9. "Two different states with the same line would each get yes to holds on day c."
    lines_held = [s["line"] for s in case["states"]
                  if s.get("line") is not None and holds(case, s["id"], c) == "yes"]
    if len(lines_held) != len(set(lines_held)):
        reasons.add("9")

    return reasons


def file_answer(case, c):
    return "reject" if reject_reasons(case, c) else "accept"


# ---------- Does a notice count on day c? ----------

def counts(case, n, c):
    # "public day is by, its recorded day is by, and either it is marked current,
    #  or it has one or more corrections and the recorded day of every one of them is after."
    corrections = corrections_of(case, n)
    return (is_by(case, n["public"], c)
            and is_by(case, n["recorded"], c)
            and (n["current"]
                 or (len(corrections) >= 1
                     and all(is_after(case, k["recorded"], c) for k in corrections))))


def ruled_out(case, n, c):
    # "public day is after, or its recorded day is after,
    #  or it has a correction whose recorded day is by."
    return (is_after(case, n["public"], c)
            or is_after(case, n["recorded"], c)
            or any(is_by(case, k["recorded"], c) for k in corrections_of(case, n)))

# A notice that neither counts nor is ruled out is "undetermined".


def some_notice_counts(case, finding_id, c):
    return any(counts(case, n, c) for n in notices_revising(case, finding_id))


def every_notice_ruled_out(case, finding_id, c):
    """True also when there is no such notice."""
    return all(ruled_out(case, n, c) for n in notices_revising(case, finding_id))


# ---------- Question `review`, about an entry ----------

def review(case, entry_id, c):
    e = by_id(case["entries"], entry_id)
    # no: "the entry's opened day is after."
    if is_after(case, e["opened"], c):
        return "no"
    # yes: opened by, relies on a finding public by, and a notice revising that finding counts.
    if is_by(case, e["opened"], c):
        for f in e["relies_on"]:
            if (is_by(case, by_id(case["findings"], f)["public"], c)
                    and some_notice_counts(case, f, c)):
                return "yes"
    # no: "every notice that revises any finding the entry relies on is ruled out."
    if all(every_notice_ruled_out(case, f, c) for f in e["relies_on"]):
        return "no"
    return "unknown"


# ---------- Question `supported`, about an entry ----------

def supported(case, entry_id, c):
    e = by_id(case["entries"], entry_id)
    review_answer = review(case, entry_id, c)

    def public(finding_id):
        return by_id(case["findings"], finding_id)["public"]

    # yes: all three sentences of the first bullet hold.
    if review_answer == "yes":
        for g in e["relies_on"]:
            if is_by(case, public(g), c) and every_notice_ruled_out(case, g, c):
                for f in listed_independent_of(case, g):
                    if is_by(case, public(f), c) and some_notice_counts(case, f, c):
                        return "yes"

    # no: "the answer to review is no."
    if review_answer == "no":
        return "no"

    # no: "every finding g the entry relies on fails in at least one of these ways".
    def fails(g):
        return (is_after(case, public(g), c)
                or some_notice_counts(case, g, c)
                or all(is_after(case, public(f), c) or every_notice_ruled_out(case, f, c)
                       for f in listed_independent_of(case, g)))

    if all(fails(g) for g in e["relies_on"]):
        return "no"
    return "unknown"


# ---------- Question `holds`, about a state ----------

def holds(case, state_id, c):
    s = by_id(case["states"], state_id)
    # yes: "beginning is by and either it is marked open or its end is after."
    if is_by(case, s["begins"], c) and (s["open"] or is_after(case, s["ends"], c)):
        return "yes"
    # no: "its end is by, or its beginning is after."
    if is_by(case, s["ends"], c) or is_after(case, s["begins"], c):
        return "no"
    return "unknown"


# ---------- Question `unlisted`, about an approval ----------

def unlisted(case, approval_id, c):
    a = by_id(case["approvals"], approval_id)
    # yes: "its effective day is by and its recorded day is after."
    if is_by(case, a["effective"], c) and is_after(case, a["recorded"], c):
        return "yes"
    # no: "its effective day is after, or its recorded day is by."
    if is_after(case, a["effective"], c) or is_by(case, a["recorded"], c):
        return "no"
    return "unknown"


# ---------- Three questions about an entry that describes a state ----------

def stale(case, entry_id, c):
    e = by_id(case["entries"], entry_id)
    s = by_id(case["states"], e["describes"])
    # yes: "the entry's opened day is by and the end of s is by."
    if is_by(case, e["opened"], c) and is_by(case, s["ends"], c):
        return "yes"
    # no: opened after; or holds for s is yes; or the beginning of s is after.
    if (is_after(case, e["opened"], c)
            or holds(case, s["id"], c) == "yes"
            or is_after(case, s["begins"], c)):
        return "no"
    return "unknown"


def ahead(case, entry_id, c):
    e = by_id(case["entries"], entry_id)
    review_answer = review(case, entry_id, c)
    holds_answer = holds(case, e["describes"], c)
    # yes: "review for the entry is yes and holds for s is yes."
    if review_answer == "yes" and holds_answer == "yes":
        return "yes"
    # no: "review is no, or holds for s is no."
    if review_answer == "no" or holds_answer == "no":
        return "no"
    return "unknown"


def silent(case, entry_id, c):
    stale_answer = stale(case, entry_id, c)
    review_answer = review(case, entry_id, c)
    # yes: "stale is yes and review is no."
    if stale_answer == "yes" and review_answer == "no":
        return "yes"
    # no: "stale is no, or review is yes."
    if stale_answer == "no" or review_answer == "yes":
        return "no"
    return "unknown"


# ---------- Answering ----------

ASK = {"review": review, "supported": supported, "holds": holds, "unlisted": unlisted,
       "stale": stale, "ahead": ahead, "silent": silent}


def answer(case, question):
    c = question["day"]
    file_says = file_answer(case, c)
    if question["ask"] == "file":
        return file_says
    # "If the file is rejected on day c, the answer to every other question ... is reject."
    if file_says == "reject":
        return "reject"
    return ASK[question["ask"]](case, question["about"], c)


def main():
    with open(os.path.join(HERE, "cases_v2.json"), encoding="utf-8") as handle:
        cases = json.load(handle)
    with open(os.path.join(HERE, "key_v2.csv"), "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["question_id", "answer"])
        for case in cases:
            for question in case["questions"]:
                writer.writerow([question["id"], answer(case, question)])


if __name__ == "__main__":
    main()
