"""Fresh-drug test (SECOND_CASE.md). Reads the curator's register in fresh/ and writes
fresh/results_v1.csv. Does not read fresh/expected.csv. Usage: python fresh_case.py
The first-run outputs of December 31 (v0.9.0), saved before the key was written, stay in fresh/results_methods.csv."""
import csv, sqlite3
from pathlib import Path
import rdflib as rdf
import final_build
import asof

F = Path(__file__).parent/"fresh"
N, TIME = asof.N, asof.TIME


def rows(name):
    with (F/f"{name}.csv").open(encoding="utf8") as s:
        return list(csv.DictReader(s))


def group(outcome):
    o = outcome.lower()
    return "cv" if "cardiovascular" in o else "nps" if ("neuropsychiatric" in o or "suicid" in o) else o


def graph():
    g = rdf.Graph().parse(data=final_build.core(), format="turtle")
    days = {str(o): s for s, o in g.subject_objects(N.isoDay)}
    need = {r["cutoff"] for r in rows("cutoffs")}
    need |= {r["public_day"] for r in rows("findings")} | {r["public_day"] for r in rows("notices")}
    need |= {r["open_day"] for r in rows("entries")} | {r["effective_day"] for r in rows("transitions")}
    for iso in need - set(days):
        days[iso] = N["v" + iso.replace("-", "")]
        g.add((days[iso], rdf.RDF.type, N.Day))
        g.add((days[iso], rdf.RDF.type, rdf.OWL.NamedIndividual))
        g.add((days[iso], N.isoDay, rdf.Literal(iso)))
    order = [days[k] for k in sorted(days)]
    for a, b in zip(order, order[1:]):
        g.add((a, TIME.before, b))
    def name(i):
        return N["var_" + i.strip()]  # the earlier histories already use some of these names
    def thing(i, kind):
        g.add((name(i), rdf.RDF.type, kind)); g.add((name(i), rdf.RDF.type, rdf.OWL.NamedIndividual)); return name(i)
    for r in rows("findings"):
        g.add((thing(r["id"], N.Finding), N.publicOn, days[r["public_day"]]))
    for r in rows("entries"):
        e = thing(r["id"], N.Entry)
        g.add((e, N.entryOn, days[r["open_day"]]))
        for f in r["finding_ids"].split(";"):
            g.add((e, N.reliesOn, name(f)))
    for r in rows("notices"):
        c = thing(r["id"], N.Change)
        g.add((c, N.publicOn, days[r["public_day"]])); g.add((c, N.revises, name(r["target_finding"])))
        # taken from the public source on its public day; no correction in the register
        g.add((c, N.recordedOn, days[r["public_day"]])); g.add((c, rdf.RDF.type, N.CurrentRecord))
    for r in rows("transitions"):
        g.add((thing(r["id"], N.Approval), N.effectiveOn, days[r["effective_day"]]))
    for t in asof.closures(g):
        g.add(t)
    return g


def sql(cutoff, exact=True, dated=True):
    db = sqlite3.connect(":memory:")
    db.execute("create table f(id, grp, day)"); db.execute("create table e(id, day, f)"); db.execute("create table n(id, day, f)")
    db.executemany("insert into f values(?,?,?)", [(r["id"], group(r["outcome"]), r["public_day"]) for r in rows("findings")])
    db.executemany("insert into e values(?,?,?)", [(r["id"], r["open_day"], f.strip()) for r in rows("entries") for f in r["finding_ids"].split(";")])
    db.executemany("insert into n values(?,?,?)", [(r["id"], r["public_day"], r["target_finding"]) for r in rows("notices")])
    link = "nf.id = ef.id" if exact else "nf.grp = ef.grp"
    when = "and n.day <= :c and ef.day <= :c" if dated else ""
    q = f"""select distinct e.id from e join f ef on ef.id = e.f join n join f nf on nf.id = n.f
            where {link} and e.day <= :c {when}"""
    return {x for x, in db.execute(q, {"c": cutoff})}


def main():
    g = graph()
    ids = [r["id"] for r in rows("entries")]
    formal = {r["id"]: r["effective_day"] for r in rows("transitions")}
    out = []
    for iso in sorted(r["cutoff"] for r in rows("cutoffs")):
        m = asof.ask(g, iso)
        owl = {x.split("var_")[-1] for x in m["ReviewByCutoff"] if x.startswith("var_")}
        none = {x.split("var_")[-1] for x in m["NoTriggerByCutoff"] if x.startswith("var_")}
        if owl | none != set(ids) or owl & none:
            raise ValueError(f"an entry is neither flagged nor proven unflagged on {iso}")
        eff = {x.split("var_")[-1] for x in m["EffectiveByCutoff"] if x.startswith("var_")}
        if eff != {k for k, d in formal.items() if d <= iso}:
            raise ValueError(f"approvals in effect differ on {iso}")
        methods = {"owl_dated_exact": owl, "sql_dated_exact": sql(iso), "sql_dated_outcome": sql(iso, exact=False),
                   "static_exact": sql(iso, dated=False), "never": set()}
        for e in ids:
            if next(r["open_day"] for r in rows("entries") if r["id"] == e) <= iso:
                out.append({"cutoff": iso, "entry": e, **{m: int(e in s) for m, s in methods.items()}})
        print(iso, sorted(owl))
    with (F/"results_v2.csv").open("w", newline="") as s:
        w = csv.DictWriter(s, list(out[0])); w.writeheader(); w.writerows(out)
    print(len(out), "decisions written")


if __name__ == "__main__":
    main()
