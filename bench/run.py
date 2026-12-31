"""Run one system over the synthetic cases.  python bench/run.py owl|sql|valid|static [SHARD OF]   (from chronos/)
Writes bench/answers_<system>.csv (question_id,answer). Scoring is in bench/score.py."""
import csv, json, sqlite3, sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))


def cases():
    return json.loads((HERE/"cases.json").read_text())


# ---------------------------------------------------------------- CHRONOS under HermiT
def owl_graph(core, c, closed=True):
    import rdflib as rdf
    import asof
    N, TIME, T = asof.N, asof.TIME, rdf.RDF.type
    g = rdf.Graph()
    for t in core:
        g.add(t)
    name = lambda x: N[f"c_{c['id'].replace('-', '_')}_{x}"]
    def thing(x, *kinds):
        for kind in kinds + (rdf.OWL.NamedIndividual,):
            g.add((name(x), T, kind))
        return name(x)
    def dated(subject, prop, value):
        for v in ([] if value is None else value if isinstance(value, list) else [value]):
            g.add((subject, prop, name(v)))
    for d, iso in c["days"].items():
        g.add((thing(d, N.Day), N.isoDay, rdf.Literal(iso)))
    for u, limits in c["bounded"].items():
        thing(u, N.Day)
        if "not_before" in limits: g.add((name(u), N.notBefore, name(limits["not_before"])))
        if "not_after" in limits: g.add((name(u), N.notAfter, name(limits["not_after"])))
    for t in c["trials"]:
        thing(t, N.Trial)
    for f in c["findings"]:
        dated(thing(f["id"], N.Finding), N.publicOn, f["public"])
        if f.get("trial"): g.add((name(f["id"]), N.fromTrial, name(f["trial"])))
    for e in c["entries"]:
        dated(thing(e["id"], N.Entry), N.entryOn, e["opened"])
        for f in e["relies_on"]: g.add((name(e["id"]), N.reliesOn, name(f)))
    for a in c["approvals"]:
        s = thing(a["id"], N.Approval, *([N.Change] if a["also_notice"] else []))
        dated(s, N.effectiveOn, a["effective"]); dated(s, N.recordedOn, a["recorded"])
    for n in c["notices"]:
        s = thing(n["id"], N.Change, *([N.CurrentRecord] if n["current"] else []))
        dated(s, N.publicOn, n["public"]); dated(s, N.recordedOn, n["recorded"])
        g.add((s, N.revises, name(n["revises"])))
        if n["corrected_by"]: g.add((s, N.correctedBy, name(n["corrected_by"])))
        if n.get("approval"): g.add((name(n["approval"]), N.implements, s))
    for st in c["states"]:
        s = thing(st["id"], N.State, *([N.OpenEnded] if st["open"] else []))
        dated(s, TIME.hasBeginning, st["begins"]); dated(s, TIME.hasEnd, st["ends"])
    for a, b in c["independent"]:
        g.add((name(a), N.independentOf, name(b)))
    known = asof.days(g)
    order = [known[k] for k in sorted(known)]
    for a, b in zip(order, order[1:]):
        g.add((a, TIME.before, b))
    if closed:
        for t in asof.closures(g):
            g.add(t)
    return g, name


def owl(todo):
    import rdflib as rdf
    import asof, final_build
    core = rdf.Graph().parse(data=final_build.core(), format="turtle")
    out = []
    for c in todo:
        g, name = owl_graph(core, c)
        local = lambda x: str(name(x)).split("#")[-1]
        by_day = {}
        for q in c["questions"]:
            by_day.setdefault(q["day"], []).append(q)
        for d, qs in by_day.items():
            try:
                m = asof.ask(g, c["days"][d])
            except asof.Inconsistent:
                out += [(q["id"], "reject") for q in qs]
                continue
            for q in qs:
                x = q["about"] and local(q["about"])
                out.append((q["id"], {
                    "file": lambda: "accept",
                    "review": lambda: asof.three(m, x, "ReviewByCutoff", "NoTriggerByCutoff"),
                    "supported": lambda: "yes" if x in m["StillSupported"] else "no",
                    "holds": lambda: asof.three(m, x, "HoldsAtCutoff", ["ExpiredByCutoff", "NotYetBegun"]),
                    "unlisted": lambda: asof.three(m, x, "EffectiveUnrecorded", ["NotYetEffective", "RecordedByCutoff"]),
                }[q["ask"]]()))
    return out


# ---------------------------------------------------------------- baselines
def one_date(c, value):
    """How a plain dated table stores a date: the exact day; a day known within limits as its earliest
    possible day, else its latest; a missing day as NULL; the first of two listed days."""
    if value is None:
        return None
    if isinstance(value, list):
        value = value[0]
    if value in c["bounded"]:
        limits = c["bounded"][value]
        value = limits.get("not_before") or limits.get("not_after")
    return c["days"][value]


def table(c):
    db = sqlite3.connect(":memory:")
    db.executescript("""create table finding(id, public); create table entry(id, opened); create table relies(entry, finding);
        create table notice(id, public, recorded, revises, corrected_by, approval); create table approval(id, effective, recorded);
        create table state(id, begins, ends); create table independent(a, b);""")
    db.executemany("insert into finding values(?,?)", [(f["id"], one_date(c, f["public"])) for f in c["findings"]])
    db.executemany("insert into entry values(?,?)", [(e["id"], one_date(c, e["opened"])) for e in c["entries"]])
    db.executemany("insert into relies values(?,?)", [(e["id"], f) for e in c["entries"] for f in e["relies_on"]])
    db.executemany("insert into notice values(?,?,?,?,?,?)", [(n["id"], one_date(c, n["public"]), one_date(c, n["recorded"]),
                   n["revises"], n["corrected_by"], n.get("approval")) for n in c["notices"]])
    db.executemany("insert into approval values(?,?,?)", [(a["id"], one_date(c, a["effective"]), one_date(c, a["recorded"])) for a in c["approvals"]])
    db.executemany("insert into state values(?,?,?)", [(s["id"], one_date(c, s["begins"]), one_date(c, s["ends"])) for s in c["states"]])
    db.executemany("insert into independent values(?,?)", [p for a, b in c["independent"] for p in ((a, b), (b, a))])
    return db


COUNTS = {
    # dated SQL: every date column compared with the question day; corrections honoured by their recorded day
    "sql": """n.public <= :c and n.recorded <= :c and (n.corrected_by is null or
              (select recorded from notice x where x.id = n.corrected_by) > :c)""",
    # effective-date graph: record time ignored; the current version of each notice, dated by its approval when it has one
    "valid": """n.corrected_by is null and coalesce((select effective from approval a where a.id = n.approval), n.public) <= :c""",
    # static graph: the current version of each notice, at every day
    "static": "n.corrected_by is null",
}


def baseline(system, todo):
    dated = system != "static"
    counts = COUNTS[system]
    review = f"""select 1 from entry e join relies r on r.entry = e.id join finding f on f.id = r.finding
                 join notice n on n.revises = f.id where e.id = :x and {'e.opened <= :c and f.public <= :c and' if dated else ''} {counts}"""
    supported = f"""select 1 from relies r join finding g on g.id = r.finding join independent i on i.a = g.id
                    join finding f on f.id = i.b join notice n on n.revises = f.id
                    where r.entry = :x and {'g.public <= :c and f.public <= :c and' if dated else ''} {counts}
                    and not exists (select 1 from notice n where n.revises = g.id and {counts})"""
    holds = ("select 1 from state where id = :x and begins <= :c and (ends is null or ends > :c)" if dated
             else "select 1 from state where id = :x and ends is null")
    unlisted = ("select 1 from approval where id = :x and effective <= :c and recorded > :c" if system == "sql"
                else "select 1 where 0")
    out = []
    for c in todo:
        db = table(c)
        yes = lambda sql, q: "yes" if db.execute(sql, {"x": q["about"], "c": c["days"][q["day"]]}).fetchone() else "no"
        for q in c["questions"]:
            if q["ask"] == "file":
                out.append((q["id"], "accept"))
            elif q["ask"] == "supported":
                out.append((q["id"], "yes" if yes(review, q) == "yes" and yes(supported, q) == "yes" else "no"))
            else:
                out.append((q["id"], yes({"review": review, "holds": holds, "unlisted": unlisted}[q["ask"]], q)))
    return out


if __name__ == "__main__":
    system = sys.argv[1]
    shard, of = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 2 else (0, 1)
    todo = cases()[shard::of]
    rows = owl(todo) if system == "owl" else baseline(system, todo)
    path = HERE/(f"answers_{system}.csv" if of == 1 else f"answers_{system}_part{shard}.csv")
    with path.open("w", newline="") as s:
        w = csv.writer(s); w.writerow(["question_id", "answer"]); w.writerows(rows)
    print(system, len(rows), "answers")
