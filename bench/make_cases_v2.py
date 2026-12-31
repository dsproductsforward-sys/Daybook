"""Second round. Generate fresh synthetic cases for the ten kinds of trouble under the tightened rules of
SPEC_v2.md. Deterministic: python make_cases_v2.py. Writes cases_v2.json. New seed, so no case repeats round one.
The answer key is written separately, from SPEC_v2.md alone."""
import datetime, json, random
from pathlib import Path

HERE = Path(__file__).parent
SEED, PER = 20270101, 12
count = 0


def case(rng, category, k):
    """A new case with k exact days in a block of its own, after the year 2100."""
    global count
    start = datetime.date(2101, 1, 1) + datetime.timedelta(days=70*count)
    count += 1
    days, at = {}, start
    for i in range(1, k + 1):
        at += datetime.timedelta(days=rng.randint(1, 8))
        days[f"d{i}"] = at.isoformat()
    return {"id": f"{category[:4]}-{count:03d}", "category": category, "days": days, "bounded": {}, "trials": [],
            "findings": [], "entries": [], "notices": [], "approvals": [], "states": [], "independent": [], "questions": []}


def finding(c, i, public, trial=None):
    c["findings"].append({"id": f"f{i}", "public": public, **({"trial": trial} if trial else {})})


def entry(c, i, opened, relies):
    c["entries"].append({"id": f"e{i}", "opened": opened, "relies_on": relies})


def notice(c, i, public, recorded, revises, current=True, corrected_by=None, approval=None):
    c["notices"].append({"id": f"n{i}", "public": public, "recorded": recorded, "revises": revises,
                         "current": current, "corrected_by": corrected_by, **({"approval": approval} if approval else {})})


def state(c, i, begins, ends, is_open, line=None):
    c["states"].append({"id": f"s{i}", "begins": begins, "ends": ends, "open": is_open, **({"line": line} if line else {})})


def describes(c, entry_id, state_id, pairs):
    """Tie an entry to the state it describes and ask the three questions about that tie."""
    next(e for e in c["entries"] if e["id"] == entry_id)["describes"] = state_id
    pairs += [("stale", entry_id), ("ahead", entry_id), ("silent", entry_id)]


def ask(c, pairs):
    """The file question and every listed question, on every exact day of the case."""
    n = 0
    for day in c["days"]:
        for kind, about in [("file", None)] + pairs:
            n += 1
            c["questions"].append({"id": f"{c['id']}-q{n:02d}", "day": day, "ask": kind, "about": about})
    return c


def basic(c, opened="d1"):
    finding(c, 1, "d1"); finding(c, 2, "d1")
    entry(c, 1, opened, ["f1"]); entry(c, 2, "d1", ["f2"])


def leakage(rng, i):
    c = case(rng, "future-information leakage", 6); basic(c, rng.choice(["d1", "d2"]))
    a = rng.choice([3, 4, 5])
    notice(c, 1, f"d{a}", f"d{a}", "f1")
    if rng.random() < 0.5 and a < 6:
        b = rng.randint(a + 1, 6); notice(c, 2, f"d{b}", f"d{b}", "f2")
    pairs = [("review", "e1"), ("review", "e2")]
    if i % 3 == 2:  # an entry that cites a finding from its own future
        lo = rng.choice([2, 3]); hi = rng.randint(lo + 1, 5)
        finding(c, 3, f"d{hi}"); entry(c, 3, f"d{lo}", ["f3"]); pairs.append(("review", "e3"))
    return ask(c, pairs)


def delayed(rng, i):
    c = case(rng, "delayed publication", 6); basic(c)
    s, l = rng.choice([2, 3]), rng.choice([4, 5, 6])
    c["approvals"].append({"id": "a1", "effective": f"d{s}", "recorded": f"d{l}", "also_notice": False})
    notice(c, 1, f"d{l}", f"d{l}", "f1", approval="a1")
    if i % 2:
        notice(c, 2, f"d{l}", f"d{l}", "f2", approval="a1")
    return ask(c, [("unlisted", "a1"), ("review", "e1"), ("review", "e2")])


def corrections(rng, i):
    c = case(rng, "retrospective corrections", 7); basic(c)
    p = 2; r1 = rng.choice([2, 3]); r2 = rng.randint(r1 + 1, 5)
    kind = i % 4
    if kind == 2:    # two separate corrections of one record
        r3 = rng.randint(r2 + 1, 7)
        notice(c, 1, f"d{p}", f"d{r1}", "f1", current=False, corrected_by=["n2", "n3"])
        notice(c, 2, f"d{p}", f"d{r2}", "f2"); notice(c, 3, f"d{p}", f"d{r3}", "f1")
    elif kind == 3:  # a correction that is itself corrected
        r3 = rng.randint(r2 + 1, 7)
        notice(c, 1, f"d{p}", f"d{r1}", "f1", current=False, corrected_by="n2")
        notice(c, 2, f"d{p}", f"d{r2}", "f2", current=False, corrected_by="n3"); notice(c, 3, f"d{p}", f"d{r3}", "f1")
    else:
        notice(c, 1, f"d{p}", f"d{r1}", "f1", current=False, corrected_by="n2")
        notice(c, 2, f"d{p}", f"d{r2}", "f2")
        if kind == 1:
            y = rng.randint(3, 5); ry = rng.randint(y, 7); notice(c, 3, f"d{y}", f"d{ry}", "f1")
    return ask(c, [("review", "e1"), ("review", "e2")])


def contradictory(rng, i):
    c = case(rng, "contradictory records", 6); basic(c)
    kind, pairs = i % 8, [("review", "e1"), ("review", "e2")]
    notice(c, 1, "d3", "d3", "f1")
    if kind == 0:
        notice(c, 2, ["d2", "d4"], "d4", "f2")
    elif kind == 1:
        notice(c, 2, "d2", "d2", "f2", current=True, corrected_by="n3"); notice(c, 3, "d2", "d4", "f2")
    elif kind == 2:
        c["states"].append({"id": "s1", "begins": "d1", "ends": "d4", "open": True}); pairs.append(("holds", "s1"))
    elif kind == 3:
        lo = rng.choice([2, 3]); hi = rng.randint(lo + 1, 5)
        c["states"].append({"id": "s1", "begins": f"d{hi}", "ends": f"d{lo}", "open": False}); pairs.append(("holds", "s1"))
    elif kind == 4:
        lo = rng.choice([2, 3]); hi = rng.randint(lo + 1, 5)
        c["bounded"]["u1"] = {"not_after": f"d{lo}", "not_before": f"d{hi}"}
        notice(c, 2, "u1", "u1", "f2")
    elif kind == 5:
        c["approvals"].append({"id": "a1", "effective": "d2", "recorded": "d2", "also_notice": True})
        pairs.append(("unlisted", "a1"))
    elif kind == 6:  # two states on one line that overlap
        lo = rng.choice([2, 3]); hi = rng.randint(lo + 1, 5)
        state(c, 1, "d1", f"d{hi}", False, "line1"); state(c, 2, f"d{lo}", None, True, "line1")
        pairs += [("holds", "s1"), ("holds", "s2")]
    else:            # a state that ends the day it begins
        d = rng.choice([2, 3, 4]); state(c, 1, f"d{d}", f"d{d}", False); pairs.append(("holds", "s1"))
    return ask(c, pairs)


def missing(rng, i):
    c = case(rng, "missing information", 6); basic(c)
    kind, pairs = i % 7, [("review", "e1"), ("review", "e2")]
    a = rng.choice([3, 4])
    if kind == 0:
        notice(c, 1, None, f"d{a}", "f1")
    elif kind == 1:
        notice(c, 1, f"d{a}", None, "f1")
    elif kind == 2:
        notice(c, 1, f"d{a}", f"d{a}", "f1", current=False)
    elif kind == 3:
        notice(c, 1, f"d{a}", f"d{a}", "f1")
        c["states"].append({"id": "s1", "begins": "d2", "ends": None, "open": False}); pairs.append(("holds", "s1"))
    elif kind == 4:
        notice(c, 1, f"d{a}", f"d{a}", "f1")
        c["approvals"].append({"id": "a1", "effective": "d2", "recorded": None, "also_notice": False})
        pairs.append(("unlisted", "a1"))
    elif kind == 5:
        c["entries"][0]["opened"] = None; notice(c, 1, f"d{a}", f"d{a}", "f1")
    else:
        notice(c, 1, f"d{a}", f"d{a}", "f1")
        state(c, 1, "d1", None, False); pairs.append(("holds", "s1")); describes(c, "e1", "s1", pairs)
    return ask(c, pairs)


def ambiguous(rng, i):
    c = case(rng, "ambiguous dates", 7); basic(c)
    kind, pairs = i % 5, [("review", "e1"), ("review", "e2")]
    lo = rng.choice([2, 3]); hi = rng.randint(lo + 1, 6)
    if kind == 0:
        c["bounded"]["u1"] = {"not_before": f"d{lo}", "not_after": f"d{hi}"}; notice(c, 1, "u1", "u1", "f1")
    elif kind == 1:
        c["bounded"]["u1"] = {"not_before": f"d{lo}"}; notice(c, 1, "u1", "u1", "f1")
    elif kind == 2:
        c["bounded"]["u1"] = {"not_after": f"d{hi}"}; notice(c, 1, "u1", "u1", "f1")
    elif kind == 3:
        c["bounded"]["u1"] = {"not_before": f"d{lo}", "not_after": f"d{hi}"}
        notice(c, 1, "d2", "d2", "f1")
        state(c, 1, "d1", "u1", False); pairs.append(("holds", "s1")); describes(c, "e1", "s1", pairs)
    else:
        c["bounded"]["u1"] = {"not_before": f"d{hi}", "not_after": f"d{lo}"}; notice(c, 1, "u1", "u1", "f1")
    return ask(c, pairs)


def corroboration(rng, i):
    c = case(rng, "independent corroboration", 6); c["trials"] = ["t1", "t2"]
    finding(c, 1, "d1", "t1"); finding(c, 2, "d1", "t2")
    entry(c, 1, rng.choice(["d1", "d2"]), ["f1", "f2"]); entry(c, 2, "d1", ["f1"])
    c["independent"].append(["f1", "f2"])
    a = rng.choice([3, 4]); notice(c, 1, f"d{a}", f"d{a}", "f1")
    if i % 3 == 1:
        b = rng.randint(a + 1, 6); notice(c, 2, f"d{b}", f"d{b}", "f2")
    elif i % 3 == 2:
        b = rng.randint(a + 1, 6); c["bounded"]["u1"] = {"not_before": f"d{a}", "not_after": f"d{b}"}
        notice(c, 2, "u1", "u1", "f2")
    return ask(c, [("review", "e1"), ("supported", "e1"), ("supported", "e2")])


def duplicates(rng, i):
    c = case(rng, "duplicate evidence", 6); c["trials"] = ["t1"]
    kind = i % 3
    finding(c, 1, "d1", "t1"); c["findings"][0]["appearances"] = 2
    a = rng.choice([3, 4, 5])
    if kind == 0:
        entry(c, 1, "d1", ["f1"])
    else:
        finding(c, 2, "d1", "t1"); entry(c, 1, "d1", ["f1", "f2"])
        if kind == 2:
            c["independent"].append(["f1", "f2"])
    notice(c, 1, f"d{a}", f"d{a}", "f1")
    return ask(c, [("review", "e1"), ("supported", "e1")])


def expired(rng, i):
    c = case(rng, "expired validity", 7); basic(c); notice(c, 1, "d4", "d4", "f1")
    cuts = sorted(rng.sample(range(2, 8), rng.choice([2, 3])))
    marks = [1] + cuts
    for n, begin in enumerate(marks, 1):
        last = n == len(marks)
        state(c, n, f"d{begin}", None if last else f"d{marks[n]}", last, "line1")
    pairs = [("holds", s["id"]) for s in c["states"]] + [("review", "e1")]
    describes(c, "e1", "s1", pairs)
    return ask(c, pairs)


def reversals(rng, i):
    c = case(rng, "regulatory reversals", 7)
    finding(c, 1, "d2"); finding(c, 2, "d2"); entry(c, 1, "d2", ["f1"]); entry(c, 2, "d2", ["f2"])
    again = i % 2 == 1
    state(c, 1, "d2", "d4", False, "line1"); state(c, 2, "d4", "d6" if again else None, not again, "line1")
    if again:
        state(c, 3, "d6", None, True, "line1")
    listed = rng.choice([4, 5])
    c["approvals"].append({"id": "a1", "effective": "d4", "recorded": f"d{listed}", "also_notice": False})
    said = "d3" if i % 4 >= 2 else "d5"   # the public notice comes before the approval, or after it
    notice(c, 1, said, said, "f1", approval="a1")
    pairs = [("holds", s["id"]) for s in c["states"]] + [("review", "e1"), ("review", "e2"), ("unlisted", "a1")]
    describes(c, "e1", "s1", pairs)
    return ask(c, pairs)


def cut(c, day):
    """The same case as it would have stood at the end of one day: every record that arrived later is taken out.
    Only the questions about what could be known that day are asked of it."""
    iso = c["days"][day]
    late = lambda v: isinstance(v, str) and v in c["days"] and c["days"][v] > iso
    findings = [f for f in c["findings"] if not late(f["public"])]
    keep = {f["id"] for f in findings}
    notices = [dict(n) for n in c["notices"] if not late(n["public"]) and not late(n["recorded"])]
    here = {n["id"] for n in notices}
    for n in notices:
        had = n["corrected_by"] if isinstance(n["corrected_by"], list) else [n["corrected_by"]] if n["corrected_by"] else []
        left = [x for x in had if x in here]
        if had and not left:
            n["current"] = True
        n["corrected_by"] = None if not left else left[0] if len(left) == 1 else left
        n.pop("approval", None)
    return {"id": f"{c['id']}@{day}", "category": "cut copy", "cut_of": c["id"], "cut_day": day,
            "days": c["days"], "bounded": c["bounded"], "trials": c["trials"], "findings": findings,
            "entries": [{"id": e["id"], "opened": e["opened"], "relies_on": [f for f in e["relies_on"] if f in keep]}
                        for e in c["entries"]],
            "notices": notices, "approvals": [], "states": [],
            "independent": [p for p in c["independent"] if set(p) <= keep],
            "questions": [{**q, "id": f"{c['id']}@{day}-{q['id'].rsplit('-', 1)[1]}"} for q in c["questions"]
                          if q["day"] == day and q["ask"] in ("file", "review", "supported")]}


if __name__ == "__main__":
    rng = random.Random(SEED)
    cases = [make(rng, i) for make in (leakage, delayed, corrections, contradictory, missing, ambiguous,
                                        corroboration, duplicates, expired, reversals) for i in range(PER)]
    cases += [cut(c, day) for c in list(cases) for day in ("d3", "d5")]
    (HERE/"cases_v2.json").write_text(json.dumps(cases, indent=1) + "\n")
    print(len(cases), "cases;", sum(len(c["questions"]) for c in cases), "questions")
