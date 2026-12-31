"""CHRONOS at scale: FDA's Safety-related Labeling Changes (SrLC) database, loaded without hand curation.
Reads scale/srlc.csv (one row per product and section: latest supplement date and database-updated date)
and scale/srlc_changes.csv (every approved supplement with the sections it changed).
Usage: python scale_case.py   writes scale/stats.json
       python scale_case.py --reason SHARD OF   (HermiT on every eligible product, in OF parallel shards)
       python scale_case.py --merge OF          (joins the shards into scale/reasoner_all.csv and scores them)"""
import collections, csv, datetime, json, random, sqlite3, statistics, sys
from pathlib import Path

HERE = Path(__file__).parent
S = HERE/"scale"
START = datetime.date(2016, 1, 1)
CODES = {"boxed warning": "BW", "4 contraindications": "C", "5 warnings and precautions": "WP",
         "6 adverse reactions": "AR", "7 drug interactions": "DI", "8 use in specific populations": "USP",
         "17 pci/pi/mg (patient counseling information/patient information/medication guide)": "MG", "other": "OTHER"}


def code(section):
    """FDA's eight section headings. Anything else is a heading inside the change text and is skipped."""
    return CODES.get(section.lower().strip())


def load():
    with (S/"srlc.csv").open(encoding="utf8") as s:
        index = {}
        for r in csv.DictReader(s):
            index[r["drug_name_id"]] = r
    with (S/"srlc_changes.csv").open(encoding="utf8") as s:
        rows = list(csv.DictReader(s))
    events = collections.defaultdict(set)      # (product, day) -> section codes
    subs = set()
    for r in rows:
        if code(r["section"]) is None:
            continue
        events[(r["drug_name_id"], r["supplement_date"])].add(code(r["section"]))
        if r["subsection"]:
            subs.add((r["drug_name_id"], r["supplement_date"], code(r["section"]), r["subsection"]))
    return index, events, subs


def day(text):
    return datetime.date.fromisoformat(text)


def pct(part, whole):
    return round(100*part/whole, 1)


def stats(index, events, subs):
    pulled = day(sorted(r["database_updated"] for r in index.values())[-1])
    products = {p for p, _ in events}
    lines = collections.defaultdict(list)       # (product, section) -> change days
    for (p, d), codes in events.items():
        for c in codes:
            lines[(p, c)].append(d)
    tracked = collections.Counter(p for p, _ in lines)
    changed = sum(len(c) for c in events.values())
    reopened = sum(tracked[p] for p, _ in events)
    per_product = collections.Counter(p for p, _ in events)
    window = (pulled - START).days
    exposure = statistics.mean((day(max(d)) - START).days/window for d in lines.values())
    # approval date against the database's own update date: known for each product's latest change
    lags = []
    for p, r in index.items():
        latest = max((d for q, d in events if q == p), default=None)
        if latest == r["supplement_date"]:
            lags.append((day(r["database_updated"]) - day(r["supplement_date"])).days)
    lags.sort()
    q = lambda f: lags[int(f*(len(lags)-1))]
    return {
        "pull": (S/"PULL.txt").read_text().split()[1],
        "products": len(products), "products_in_index": len(index),
        "approved_changes": len(events), "section_changes": changed, "subsection_changes": len(subs),
        "first_day": min(d for _, d in events), "last_day": max(d for _, d in events),
        "section_mix": dict(collections.Counter(c for v in events.values() for c in v).most_common()),
        "tracked_lines": len(lines), "mean_tracked_lines_per_product": round(len(lines)/len(products), 2),
        "mean_sections_changed_per_event": round(changed/len(events), 2),
        "lines_reopened_by_product_alert": reopened, "lines_actually_changed": changed,
        "needless_line_reviews_pct": pct(reopened - changed, reopened),
        "products_with_2plus_changes_pct": pct(sum(n > 1 for n in per_product.values()), len(products)),
        "lines_changed_2plus_pct": pct(sum(len(d) > 1 for d in lines.values()), len(lines)),
        "snapshot_exposure_pct": round(100*exposure, 1),
        "lag_n": len(lags), "lag_listed_later_pct": pct(sum(l > 0 for l in lags), len(lags)),
        "lag_same_day": sum(l == 0 for l in lags), "lag_negative": sum(l < 0 for l in lags),
        "lag_q1": q(.25), "lag_median": q(.5), "lag_q3": q(.75), "lag_p90": q(.9), "lag_max": lags[-1],
        "lag_over_30_days_pct": pct(sum(l > 30 for l in lags), len(lags)),
    }


def feed_graph(index, events):
    """The whole feed in CHRONOS terms, as RDF. Listing dates are known only for each product's latest change,
    so earlier changes carry their signed date alone. Returns the graph; it is not saved or reasoned over whole."""
    import rdflib as rdf
    N = rdf.Namespace("urn:uuid:a30f19d8-01d1-4c3f-8472-50c89c549a76#")
    TIME = rdf.Namespace("http://www.w3.org/2006/time#")
    g = rdf.Graph()
    T, NI = rdf.RDF.type, rdf.OWL.NamedIndividual
    days = {}
    def d(iso):
        if iso not in days:
            days[iso] = N["day" + iso.replace("-", "")]
            g.add((days[iso], T, N.Day)); g.add((days[iso], T, NI)); g.add((days[iso], N.isoDay, rdf.Literal(iso)))
        return days[iso]
    for (p, iso), codes in sorted(events.items()):
        r = index[p]
        drug = N[f"p{p}"]
        if (drug, T, N.Drug) not in g:
            g.add((drug, T, N.Drug)); g.add((drug, T, NI)); g.add((drug, rdf.RDFS.label, rdf.Literal(r["drug_name"])))
            g.add((drug, rdf.RDFS.seeAlso, rdf.URIRef(
                "https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=" + r["application"])))
        approval = N[f"p{p}_a{iso.replace('-', '')}"]
        g.add((approval, T, N.Approval)); g.add((approval, T, NI))
        g.add((approval, N.effectiveOn, d(iso))); g.add((approval, N.aboutDrug, drug))
        for c in sorted(codes):
            text, line = N[f"p{p}_text_{c}"], N[f"p{p}_line_{c}"]
            if (text, T, N.Finding) not in g:
                g.add((text, T, N.Finding)); g.add((text, T, NI)); g.add((text, N.publicOn, d(START.isoformat())))
                g.add((line, T, N.Entry)); g.add((line, T, NI)); g.add((line, N.entryOn, d(START.isoformat())))
                g.add((line, N.aboutDrug, drug)); g.add((line, N.reliesOn, text))
            change = N[f"p{p}_c{iso.replace('-', '')}_{c}"]
            g.add((change, T, N.Change)); g.add((change, T, NI)); g.add((change, N.revises, text))
            g.add((approval, N.implements, change))
            if iso == r["supplement_date"]:
                g.add((change, N.publicOn, d(r["database_updated"])))
    order = [days[k] for k in sorted(days)]
    for a, b in zip(order, order[1:]):
        g.add((a, TIME.before, b))
    return g


_core = None


def module(index, events, product):
    """One product's latest change in CHRONOS terms: an approval effective on the supplement date and recorded on
    the database-updated date, and one listed change per section. Lines are illustrative monograph lines, one per
    section the product has ever changed. Each day is answered twice: over the whole module, and over a copy that
    holds only what the database had shown by that day."""
    import rdflib as rdf
    import final_build, asof
    global _core
    if _core is None:
        _core = rdf.Graph().parse(data=final_build.core(), format="turtle")
    N, TIME = asof.N, asof.TIME
    r = index[product]
    signed, listed = r["supplement_date"], r["database_updated"]
    sections = sorted({c for (p, d), cs in events.items() if p == product for c in cs})
    hit = events[(product, signed)]
    one = datetime.timedelta(days=1)
    cutoffs = sorted({(day(signed) - one).isoformat(), signed, (day(listed) - one).isoformat(), listed})

    def build(through=None):
        g = rdf.Graph()
        for t in _core:
            g.add(t)
        days = {str(o): s for s, o in g.subject_objects(N.isoDay)}
        for iso in set(cutoffs) | {START.isoformat()}:
            if iso not in days:
                days[iso] = N["s" + iso.replace("-", "")]
                g.add((days[iso], rdf.RDF.type, N.Day)); g.add((days[iso], rdf.RDF.type, rdf.OWL.NamedIndividual))
                g.add((days[iso], N.isoDay, rdf.Literal(iso)))
        order = [days[k] for k in sorted(days)]
        for a, b in zip(order, order[1:]):
            g.add((a, TIME.before, b))
        def thing(name, *kinds):
            for kind in kinds + (rdf.OWL.NamedIndividual,):
                g.add((N[name], rdf.RDF.type, kind))
            return N[name]
        for c in sections:
            g.add((thing(f"s_text_{c}", N.Finding), N.publicOn, days[START.isoformat()]))
            e = thing(f"s_line_{c}", N.Entry)
            g.add((e, N.entryOn, days[START.isoformat()])); g.add((e, N.reliesOn, N[f"s_text_{c}"]))
        if through is None or listed <= through:  # the database shows nothing of this change before its update day
            a = thing("s_approval", N.Approval)
            g.add((a, N.effectiveOn, days[signed])); g.add((a, N.recordedOn, days[listed]))
            g.add((a, N.daysToListing, rdf.Literal((day(listed) - day(signed)).days)))
            for c in hit:
                ch = thing(f"s_listed_{c}", N.Change, N.CurrentRecord)
                g.add((ch, N.publicOn, days[listed])); g.add((ch, N.recordedOn, days[listed]))
                g.add((ch, N.revises, N[f"s_text_{c}"])); g.add((a, N.implements, ch))
        for t in asof.closures(g):
            g.add(t)
        return g

    whole, out = build(), []
    for iso in cutoffs:
        m, cut = asof.ask(whole, iso), asof.ask(build(iso), iso)
        same = all({x for x in m[k] if x.startswith("s_")} == {x for x in cut[k] if x.startswith("s_")}
                   for k in ("ReviewByCutoff", "NoTriggerByCutoff"))
        same = same and (("s_approval" in m["EffectiveByCutoff"] and "s_approval" in m["RecordedByCutoff"])
                         == ("s_approval" in cut["EffectiveByCutoff"]))
        for c in sections:
            line = f"s_line_{c}"
            out.append({"product": product, "cutoff": iso, "line": c, "signed": signed, "listed": listed,
                        "owl": int(line in m["ReviewByCutoff"]), "owl_no_notice": int(line in m["NoTriggerByCutoff"]),
                        "owl_approval_in_effect": int("s_approval" in m["EffectiveByCutoff"]),
                        "owl_in_effect_unlisted": int("s_approval" in m["EffectiveUnrecorded"]),
                        "owl_slow_listing": int("s_approval" in m["SlowListing"]),
                        "same_without_later_records": int(same),
                        "by_listing_date": int(c in hit and listed <= iso),
                        "by_approval_date": int(c in hit and signed <= iso),
                        "product_alert": int(listed <= iso), "expected": int(c in hit and listed <= iso),
                        "expected_approval": int(signed <= iso),
                        "expected_unlisted": int(signed <= iso < listed),
                        "expected_slow": int((day(listed) - day(signed)).days >= 30)})
    return out


def eligible(index, events):
    """Products whose latest change has both dates in order: signed first, database updated later."""
    return sorted((p for p, r in index.items() if (p, r["supplement_date"]) in events
                   and START.isoformat() < r["supplement_date"] < r["database_updated"]), key=int)


def reason(index, events, shard, of):
    todo = eligible(index, events)[shard::of]
    rows = []
    for i, p in enumerate(todo, 1):
        rows += module(index, events, p)
        if i % 100 == 0:
            print(shard, i, len(todo), flush=True)
    with (S/f"reasoner_part{shard}.csv").open("w", newline="") as s:
        w = csv.DictWriter(s, list(rows[0])); w.writeheader(); w.writerows(rows)


def merge(index, events, of):
    rows = []
    for shard in range(of):
        with (S/f"reasoner_part{shard}.csv").open() as s:
            rows += [{k: (v if k in ("product", "cutoff", "line", "signed", "listed") else int(v)) for k, v in r.items()}
                     for r in csv.DictReader(s)]
    rows.sort(key=lambda r: (int(r["product"]), r["cutoff"], r["line"]))
    with (S/"reasoner_all.csv").open("w", newline="") as s:
        w = csv.DictWriter(s, list(rows[0])); w.writeheader(); w.writerows(rows)
    for shard in range(of):
        (S/f"reasoner_part{shard}.csv").unlink()
    score = lambda k, key="expected": sum(r[k] == r[key] for r in rows)
    return {"products": len({r["product"] for r in rows}), "eligible_products": len(eligible(index, events)),
            "decisions": len(rows), "reasoner_runs": len({(r["product"], r["cutoff"]) for r in rows}),
            "owl_matches_listing_key": score("owl"),
            "owl_three_valued_complete": sum(r["owl"] + r["owl_no_notice"] == 1 for r in rows),
            "owl_unlisted_matches": score("owl_in_effect_unlisted", "expected_unlisted"),
            "in_effect_unlisted_decisions": sum(r["owl_in_effect_unlisted"] for r in rows),
            "owl_slow_listing_matches": score("owl_slow_listing", "expected_slow"),
            "slow_listing_products": len({r["product"] for r in rows if r["owl_slow_listing"]}),
            "same_without_later_records": sum(r["same_without_later_records"] for r in rows),
            "owl_approval_matches": score("owl_approval_in_effect", "expected_approval"),
            "approval_dated_matches": score("by_approval_date"),
            "approval_dated_early_flags": sum(r["by_approval_date"] > r["expected"] for r in rows),
            "product_alert_matches": score("product_alert"),
            "product_alert_needless_flags": sum(r["product_alert"] > r["expected"] for r in rows)}


if __name__ == "__main__":
    index, events, subs = load()
    if sys.argv[1:2] == ["--reason"]:            # python scale_case.py --reason SHARD OF
        reason(index, events, int(sys.argv[2]), int(sys.argv[3]))
        sys.exit()
    out = stats(index, events, subs)
    graph = feed_graph(index, events)
    out["feed_graph_triples"] = len(graph)
    out["feed_graph_individuals"] = len(set(graph.subjects(__import__("rdflib").RDF.type, __import__("rdflib").OWL.NamedIndividual)))
    if sys.argv[1:2] == ["--merge"]:             # python scale_case.py --merge OF
        out["reasoner"] = merge(index, events, int(sys.argv[2]))
    elif (S/"stats.json").exists():
        out["reasoner"] = json.loads((S/"stats.json").read_text()).get("reasoner")
    (S/"stats.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
