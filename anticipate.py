"""Anticipation test on FDA's feed, exactly as fixed in scale/ANTICIPATION_PLAN.md.
Usage: python anticipate.py   writes scale/anticipation.json and scale/anticipation_flags.csv"""
import bisect, collections, csv, datetime, json, statistics
from pathlib import Path

S = Path(__file__).parent/"scale"
SECTIONS = {"boxed warning": "BW", "4 contraindications": "C", "5 warnings and precautions": "WP",
            "6 adverse reactions": "AR", "7 drug interactions": "DI", "8 use in specific populations": "USP",
            "17 pci/pi/mg (patient counseling information/patient information/medication guide)": "MG"}
VISIBLE, WINDOW, BROAD = 30, 365, 25
ordinal = lambda iso: datetime.date.fromisoformat(iso).toordinal()


def load():
    products = {}
    with (S/"srlc.csv").open(encoding="utf8") as s:
        for r in csv.DictReader(s):
            products[r["drug_name_id"]] = (r["active_ingredient"].strip().upper(), r["application"])
    lines = collections.defaultdict(set)
    with (S/"srlc_changes.csv").open(encoding="utf8") as s:
        for r in csv.DictReader(s):
            code = SECTIONS.get(r["section"].lower().strip())
            if code:
                lines[(r["drug_name_id"], code)].add(ordinal(r["supplement_date"]))
    lines = {k: sorted(v) for k, v in lines.items()}
    first = {}
    for (p, _), days in lines.items():
        first[p] = min(first.get(p, days[0]), days[0])
    return products, lines, {p: d + VISIBLE for p, d in first.items()}


def ingredient_siblings(products, known):
    groups = collections.defaultdict(list)
    for p, (ingredient, _) in products.items():
        if ingredient and p in known:
            groups[ingredient].append(p)
    return {p: [q for q in group if products[q][1] != products[p][1]] for group in groups.values() for p in group}


def class_siblings(products, known):
    actions = {}
    with (S/"mesh.csv").open(encoding="utf8") as s:
        for r in csv.DictReader(s):
            actions[r["ingredient"]] = {a for a in r["pharmacological_actions"].split("|") if a}
    size = collections.Counter(a for acts in actions.values() for a in acts)
    of = {}
    for p, (ingredient, _) in products.items():
        if ingredient and p in known:
            of[p] = {a for part in ingredient.split(";") for a in actions.get(part.strip(), ()) if size[a] <= BROAD}
    members = collections.defaultdict(set)
    for p, acts in of.items():
        for a in acts:
            members[a].add(p)
    out = {}
    for p, acts in of.items():
        peers = set().union(*(members[a] for a in acts)) if acts else set()
        out[p] = sorted(q for q in peers if products[q][0] != products[p][0] and products[q][1] != products[p][1])
    return out, {"actions_used": len(members), "actions_too_broad": sum(n > BROAD for n in size.values())}


def changed(lines, key, after, through):
    """Is there a change on this line signed after `after` and on or before `through`?"""
    days = lines.get(key, ())
    return bisect.bisect_right(days, through) > bisect.bisect_right(days, after)


def run(products, lines, known, siblings, label):
    end = max(d[-1] for d in lines.values())
    events = sorted((d + VISIBLE, p, s, d) for (p, s), days in lines.items() for d in days)
    opened, flags, already = {}, [], 0
    for v, a, s, d in events:
        for b in siblings.get(a, ()):
            if known[b] > v:
                continue
            if changed(lines, (b, s), d - WINDOW - 1, v):
                already += 1
                continue
            if (b, s) in opened and v - opened[(b, s)][-1] <= WINDOW:
                continue
            opened.setdefault((b, s), []).append(v)
            flags.append({"kind": label, "product": b, "section": s, "opened": v, "trigger_product": a, "trigger_signed": d,
                          "scored": int(v + WINDOW <= end), "hit": int(changed(lines, (b, s), v, v + WINDOW))})
    scored = [f for f in flags if f["scored"]]
    has_sibling = {p for p, q in siblings.items() if q}

    def is_open(key, v):
        days = opened.get(key, ())
        i = bisect.bisect_right(days, v)
        return i > 0 and v - days[i-1] <= WINDOW

    cache = {}
    def base(s, v):
        if (s, v) not in cache:
            tally = {"sib": [0, 0], "all": [0, 0]}
            for p, day in known.items():
                if day > v or is_open((p, s), v):
                    continue
                hit = changed(lines, (p, s), v, v + WINDOW)
                for name in (("sib", "all") if p in has_sibling else ("all",)):
                    tally[name][0] += hit; tally[name][1] += 1
            cache[(s, v)] = {k: (h/n if n else 0.0) for k, (h, n) in tally.items()}
        return cache[(s, v)]

    rates = [base(f["section"], f["opened"]) for f in scored]
    start = ordinal("2017-01-01")
    eligible = covered = 0
    leads = []
    for (p, s), days in lines.items():
        if p not in has_sibling:
            continue
        for t in days:
            if t < start:
                continue
            eligible += 1
            mine = opened.get((p, s), ())
            i = bisect.bisect_left(mine, t)
            if i > 0 and t - mine[i-1] <= WINDOW:
                covered += 1; leads.append(t - mine[i-1])
    leads.sort()
    q = lambda f: leads[int(f*(len(leads)-1))] if leads else None
    pct = lambda a, b: round(100*a/b, 1) if b else None
    by = {}
    for s in sorted(set(f["section"] for f in scored)):
        part = [f for f in scored if f["section"] == s]
        by[s] = {"flags": len(part), "hits": sum(f["hit"] for f in part), "precision_pct": pct(sum(f["hit"] for f in part), len(part)),
                 "base_pct": round(100*statistics.mean(base(f["section"], f["opened"])["sib"] for f in part), 1)}
    hits = sum(f["hit"] for f in scored)
    primary = statistics.mean(r["sib"] for r in rates) if rates else 0
    return flags, {
        "products_with_a_sibling": len(has_sibling), "flags": len(flags), "scored_flags": len(scored),
        "open_not_scored": len(flags) - len(scored), "sibling_already_changed": already,
        "hits": hits, "precision_pct": pct(hits, len(scored)),
        "base_rate_primary_pct": round(100*primary, 1),
        "base_rate_all_products_pct": round(100*statistics.mean(r["all"] for r in rates), 1) if rates else None,
        "lift": round(hits/len(scored)/primary, 2) if scored and primary else None,
        "changes_eligible_for_coverage": eligible, "changes_covered": covered, "coverage_pct": pct(covered, eligible),
        "lead_days_q1": q(.25), "lead_days_median": q(.5), "lead_days_q3": q(.75), "by_section": by,
        "last_signed_day": datetime.date.fromordinal(end).isoformat()}


if __name__ == "__main__":
    products, lines, known = load()
    out, rows = {}, []
    flags, out["ingredient"] = run(products, lines, known, ingredient_siblings(products, known), "ingredient")
    rows += flags
    if (S/"mesh.csv").exists():
        peers, note = class_siblings(products, known)
        flags, out["class"] = run(products, lines, known, peers, "class")
        out["class"].update(note)
        rows += flags
    for f in rows:
        for k in ("opened", "trigger_signed"):
            f[k] = datetime.date.fromordinal(f[k]).isoformat()
    with (S/"anticipation_flags.csv").open("w", newline="") as s:
        w = csv.DictWriter(s, list(rows[0])); w.writeheader(); w.writerows(rows)
    (S/"anticipation.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
