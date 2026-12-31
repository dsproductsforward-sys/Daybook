"""Generate the synthetic cases for the ten kinds of trouble. Deterministic: python make_cases.py
Writes cases.json. The answer key is written separately, from SPEC.md alone."""
import datetime, json, random
from pathlib import Path

HERE = Path(__file__).parent
SEED, PER = 20261231, 12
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
    p = 2; r1 = rng.choice([2, 3]); r2 = rng.randint(r1 + 1, 6)
    notice(c, 1, f"d{p}", f"d{r1}", "f1", current=False, corrected_by="n2")
    notice(c, 2, f"d{p}", f"d{r2}", "f2")
    if i % 2:
        y = rng.randint(3, 5); ry = rng.randint(y, 7); notice(c, 3, f"d{y}", f"d{ry}", "f1")
    return ask(c, [("review", "e1"), ("review", "e2")])


def contradictory(rng, i):
    c = case(rng, "contradictory records", 6); basic(c)
    kind, pairs = i % 6, [("review", "e1"), ("review", "e2")]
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
    else:
        c["approvals"].append({"id": "a1", "effective": "d2", "recorded": "d2", "also_notice": True})
        pairs.append(("unlisted", "a1"))
    return ask(c, pairs)


def missing(rng, i):
    c = case(rng, "missing information", 6); basic(c)
    kind, pairs = i % 6, [("review", "e1"), ("review", "e2")]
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
    else:
        c["entries"][0]["opened"] = None; notice(c, 1, f"d{a}", f"d{a}", "f1")
    return ask(c, pairs)


def ambiguous(rng, i):
    c = case(rng, "ambiguous dates", 7); basic(c)
    kind, pairs = i % 4, [("review", "e1"), ("review", "e2")]
    lo = rng.choice([2, 3]); hi = rng.randint(lo + 1, 6)
    if kind == 0:
        c["bounded"]["u1"] = {"not_before": f"d{lo}", "not_after": f"d{hi}"}; notice(c, 1, "u1", "u1", "f1")
    elif kind == 1:
        c["bounded"]["u1"] = {"not_before": f"d{lo}"}; notice(c, 1, "u1", "u1", "f1")
    elif kind == 2:
        c["bounded"]["u1"] = {"not_after": f"d{hi}"}; notice(c, 1, "u1", "u1", "f1")
    else:
        c["bounded"]["u1"] = {"not_before": f"d{lo}", "not_after": f"d{hi}"}
        notice(c, 1, "d2", "d2", "f1")
        c["states"].append({"id": "s1", "begins": "d1", "ends": "u1", "open": False}); pairs.append(("holds", "s1"))
    return ask(c, pairs)


def corroboration(rng, i):
    c = case(rng, "independent corroboration", 6); c["trials"] = ["t1", "t2"]
    finding(c, 1, "d1", "t1"); finding(c, 2, "d1", "t2")
    entry(c, 1, rng.choice(["d1", "d2"]), ["f1", "f2"]); entry(c, 2, "d1", ["f1"])
    c["independent"].append(["f1", "f2"])
    a = rng.choice([3, 4]); notice(c, 1, f"d{a}", f"d{a}", "f1")
    if i % 2:
        b = rng.randint(a + 1, 6); notice(c, 2, f"d{b}", f"d{b}", "f2")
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
        c["states"].append({"id": f"s{n}", "begins": f"d{begin}", "ends": None if last else f"d{marks[n]}",
                            "open": last})
    return ask(c, [("holds", s["id"]) for s in c["states"]] + [("review", "e1")])


def reversals(rng, i):
    c = case(rng, "regulatory reversals", 7)
    finding(c, 1, "d2"); finding(c, 2, "d2"); entry(c, 1, "d2", ["f1"]); entry(c, 2, "d2", ["f2"])
    again = i % 2 == 1
    c["states"].append({"id": "s1", "begins": "d2", "ends": "d4", "open": False})
    c["states"].append({"id": "s2", "begins": "d4", "ends": "d6" if again else None, "open": not again})
    if again:
        c["states"].append({"id": "s3", "begins": "d6", "ends": None, "open": True})
    listed = rng.choice([4, 5])
    c["approvals"].append({"id": "a1", "effective": "d4", "recorded": f"d{listed}", "also_notice": False})
    notice(c, 1, "d5", "d5", "f1", approval="a1")
    return ask(c, [("holds", s["id"]) for s in c["states"]] + [("review", "e1"), ("review", "e2"), ("unlisted", "a1")])


if __name__ == "__main__":
    rng = random.Random(SEED)
    cases = [make(rng, i) for make in (leakage, delayed, corrections, contradictory, missing, ambiguous,
                                        corroboration, duplicates, expired, reversals) for i in range(PER)]
    (HERE/"cases.json").write_text(json.dumps(cases, indent=1) + "\n")
    print(len(cases), "cases;", sum(len(c["questions"]) for c in cases), "questions")
