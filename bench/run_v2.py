"""Second round: run one system over bench/cases_v2.json.   python bench/run_v2.py owl|valid|static [SHARD OF]
(from chronos/). Writes bench/answers_<system>_v2.csv (question_id,answer). Rules: SPEC_v2.md. Key: key_v2.csv,
written blind and committed before this file existed. The strong SQL baseline is sql_strong.py, also written blind.
  owl     the ontology under HermiT
  valid   a graph with one timeline: effective dates only, current version of each record
  static  a graph with no dates: current version of each record"""
import csv, json, sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))


def cases():
    return json.loads((HERE/"cases_v2.json").read_text())


def listed(value):
    return [] if value is None else value if isinstance(value, list) else [value]


# ---------------------------------------------------------------- the ontology under HermiT
def owl_graph(core, c, closed=True):
    """One case as individuals of the ontology. closed=False leaves out the closure and integrity statements."""
    import rdflib as rdf
    import asof
    N, TIME, T = asof.N, asof.TIME, rdf.RDF.type
    g = rdf.Graph()
    for t in core:
        g.add(t)
    name = lambda x: N[f"c_{c['id'].replace('-', '_').replace('@', '_at_')}_{x}"]
    def thing(x, *kinds):
        for kind in kinds + (rdf.OWL.NamedIndividual,):
            g.add((name(x), T, kind))
        return name(x)
    def dated(subject, prop, value):
        for v in listed(value):
            g.add((subject, prop, name(v)))
    complete = []                                  # where the case says its list of corrections is complete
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
    for st in c["states"]:
        s = thing(st["id"], N.State, *([N.OpenEnded] if st["open"] else []))
        span = thing(st["id"] + "_span", N.Span)
        g.add((s, TIME.hasTime, span))
        dated(span, TIME.hasBeginning, st["begins"]); dated(span, TIME.hasEnd, st["ends"])
        if st.get("line"): g.add((s, N.onLine, thing("line_" + st["line"], N.StatusLine)))
    for e in c["entries"]:
        dated(thing(e["id"], N.Entry), N.entryOn, e["opened"])
        for f in e["relies_on"]: g.add((name(e["id"]), N.reliesOn, name(f)))
        if e.get("describes"): g.add((name(e["id"]), N.describes, name(e["describes"])))
    for a in c["approvals"]:
        s = thing(a["id"], N.Approval, *([N.Change] if a["also_notice"] else []))
        dated(s, N.effectiveOn, a["effective"]); dated(s, N.recordedOn, a["recorded"])
        complete.append((s, ()))
    for n in c["notices"]:
        s = thing(n["id"], N.Change)
        dated(s, N.publicOn, n["public"]); dated(s, N.recordedOn, n["recorded"])
        g.add((s, N.revises, name(n["revises"])))
        correctors = [name(x) for x in listed(n["corrected_by"])]
        for x in correctors: g.add((s, N.correctedBy, x))
        if n["current"]: complete.append((s, ()))            # the file says: no correction
        elif correctors: complete.append((s, correctors))     # the file lists every correction it holds
        if n.get("approval"): g.add((name(n["approval"]), N.implements, s))
    for a, b in c["independent"]:
        g.add((name(a), N.independentOf, name(b)))
    known = asof.days(g)
    order = [known[k] for k in sorted(known)]
    for a, b in zip(order, order[1:]):
        g.add((a, TIME.before, b))
    if closed:
        for t in asof.closures(g, records=False):
            g.add(t)
        text = asof.HEAD + "\n".join(asof._only(s, "correctedBy", values) for s, values in complete)
        for t in rdf.Graph().parse(data=text, format="turtle"):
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
            out += [(q["id"], "accept" if q["ask"] == "file" else asof.answer(m, local(q["about"]), q["ask"])) for q in qs]
    return out


# ---------------------------------------------------------------- two graphs with less time in them
def baseline(system, todo):
    out = []
    for c in todo:
        def D(value):
            """How a plain graph stores a date: the exact day; a bounded day as its earliest possible day, else its
            latest; a missing day as nothing; the first of two listed days."""
            value = (listed(value) or [None])[0]
            if value in c["bounded"]:
                value = c["bounded"][value].get("not_before") or c["bounded"][value].get("not_after")
            return c["days"].get(value)
        by = lambda value, day: D(value) is not None and D(value) <= day
        F = {f["id"]: f for f in c["findings"]}
        E = {e["id"]: e for e in c["entries"]}
        A = {a["id"]: a for a in c["approvals"]}
        S = {s["id"]: s for s in c["states"]}
        pairs = {(a, b) for a, b in c["independent"]} | {(b, a) for a, b in c["independent"]}
        dated = system == "valid"
        def counts(n, day):
            if n["corrected_by"]: return False
            return not dated or by(A[n["approval"]]["effective"] if n.get("approval") in A else n["public"], day)
        revised = lambda f, day: any(n["revises"] == f and counts(n, day) for n in c["notices"])
        seen = lambda f, day: not dated or by(F[f]["public"], day)
        def review(e, day):
            return (not dated or by(E[e]["opened"], day)) and any(seen(f, day) and revised(f, day) for f in E[e]["relies_on"])
        def supported(e, day):
            return review(e, day) and any(seen(g, day) and not revised(g, day) and any(
                a == g and seen(f, day) and revised(f, day) for a, f in pairs) for g in E[e]["relies_on"])
        def holds(s, day):
            if not dated: return S[s]["ends"] is None
            return by(S[s]["begins"], day) and not by(S[s]["ends"], day)
        def stale(e, day):
            s = S[E[e]["describes"]]
            return s["ends"] is not None and (not dated or (by(E[e]["opened"], day) and by(s["ends"], day)))
        ask = {"review": review, "supported": supported, "holds": holds, "stale": stale, "unlisted": lambda x, day: False,
               "ahead": lambda e, day: review(e, day) and holds(E[e]["describes"], day),
               "silent": lambda e, day: stale(e, day) and not review(e, day)}
        for q in c["questions"]:
            out.append((q["id"], "accept" if q["ask"] == "file" else
                        "yes" if ask[q["ask"]](q["about"], c["days"][q["day"]]) else "no"))
    return out


if __name__ == "__main__":
    system = sys.argv[1]
    shard, of = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 2 else (0, 1)
    todo = cases()[shard::of]
    rows = owl(todo) if system == "owl" else baseline(system, todo)
    path = HERE/(f"answers_{system}_v2.csv" if of == 1 else f"answers_{system}_v2_part{shard}.csv")
    with path.open("w", newline="") as s:
        w = csv.writer(s); w.writerow(["question_id", "answer"]); w.writerows(rows)
    print(system, len(rows), "answers")
