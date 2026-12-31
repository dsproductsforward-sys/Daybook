"""Cross-check every supplement date in our copy of FDA's SrLC database against FDA's Drugs@FDA data files.
Usage: python -I crosscheck.py DRUGSATFDA.zip   (zip from https://www.fda.gov/media/89850/download)
Reads srlc.csv and srlc_changes.csv next to this script; writes crosscheck.csv (one row per product's latest
change), crosscheck_flags.csv (latest changes not in class A) and prints the counts used in CROSSCHECK.md.

Unit: one product and supplement date. SrLC may print several supplement numbers under one date.
 A  an approved supplement with that number has exactly that date (for a date printed with several numbers: at least one)
 B  none is A, and at least one of the numbers is approved in Drugs@FDA, on a different date
 N  the number is not listed for that application, but another approved supplement has exactly that date
 C  the number is not listed (or we hold none), no approval on that date, one within 7 days
 D  the number is not listed (or we hold none), and no approval within 7 days
 E  the application is not in Submissions.txt
A change with no number that has an approval on its date is A (date only)."""
import collections, csv, datetime, hashlib, io, random, statistics, sys, zipfile
from pathlib import Path

HERE = Path(__file__).parent
day = datetime.date.fromisoformat


def table(z, name):
    text = io.TextIOWrapper(z.open(name), encoding="cp1252", newline="")
    return csv.DictReader(text, delimiter="\t", quoting=csv.QUOTE_NONE)


def load(path):
    with zipfile.ZipFile(path) as z:
        subs, letters = collections.defaultdict(list), collections.defaultdict(set)
        for r in table(z, "Submissions.txt"):
            if r["SubmissionStatus"].strip() == "AP" and r["SubmissionStatusDate"].strip():
                subs[r["ApplNo"].strip()].append((r["SubmissionType"].strip(), int(r["SubmissionNo"]),
                                                  r["SubmissionStatusDate"][:10]))
        for r in table(z, "ApplicationDocs.txt"):
            if r["ApplicationDocsTypeID"].strip() == "1" and r["SubmissionType"].strip() == "SUPPL":
                letters[(r["ApplNo"].strip(), int(r["SubmissionNo"]))].add(r["ApplicationDocsURL"].strip())
        kinds = collections.Counter(r["ApplType"].strip() for r in table(z, "Applications.txt"))
    return subs, letters, kinds


def classify(appl, when, numbers, subs):
    """class, matched or contradicting supplement number, Drugs@FDA date, signed days (Drugs@FDA minus SrLC), note"""
    if appl not in subs:
        return "E", "", "", "", ""
    rows = [(n, d) for t, n, d in subs[appl] if t == "SUPPL"]
    known = {n: d for n, d in rows}
    gap = lambda d: (day(d) - day(when)).days
    same_day = sorted(n for n, d in rows if d == when)
    note = []
    if same_day and not set(same_day) & set(numbers):
        note.append("another supplement approved on the SrLC date: " + " ".join(f"S-{n}" for n in same_day))
    if any(t == "ORIG" and d == when for t, _, d in subs[appl]):
        note.append("an original approval has the SrLC date")
    good = [n for n in numbers if known.get(n) == when]
    off = [n for n in numbers if n in known and known[n] != when]
    absent = [n for n in numbers if n not in known]
    if good:
        if off:
            note.append("also printed under this date but approved on another: " +
                        " ".join(f"S-{n} {known[n]}" for n in off))
        if absent:
            note.append("also printed but not listed: " + " ".join(f"S-{n}" for n in absent))
        return "A", good[0], when, 0, "; ".join(note)
    if off:
        n = min(off, key=lambda n: abs(gap(known[n])))
        return "B", n, known[n], gap(known[n]), "; ".join(note)
    if same_day:
        return ("N" if numbers else "A"), same_day[0], when, 0, "; ".join(note)
    if rows:
        n, d = min(rows, key=lambda x: abs(gap(x[1])))
        return ("C" if abs(gap(d)) <= 7 else "D"), n, d, gap(d), "; ".join(note)
    return "D", "", "", "", "; ".join(note)


def lag_line(name, lags):
    lags = sorted(lags)
    q = lambda f: lags[int(f*(len(lags) - 1))]          # same rule as scale_case.py
    print(f"{name}: n={len(lags)} later={100*sum(l > 0 for l in lags)/len(lags):.2f}% median={q(.5)} q1={q(.25)} "
          f"q3={q(.75)} p90={q(.9)} max={lags[-1]} same={sum(l == 0 for l in lags)} negative={sum(l < 0 for l in lags)} "
          f">30={sum(l > 30 for l in lags)} ({100*sum(l > 30 for l in lags)/len(lags):.1f}%) >=30={sum(l >= 30 for l in lags)}")


def main(path):
    print("zip sha256", hashlib.sha256(Path(path).read_bytes()).hexdigest(), Path(path).stat().st_size, "bytes")
    subs, letters, kinds = load(path)
    print("application types in the files", dict(kinds))
    with (HERE/"srlc.csv").open(encoding="utf8") as s:
        index = {r["drug_name_id"]: r for r in csv.DictReader(s)}
    events = collections.defaultdict(set)
    with (HERE/"srlc_changes.csv").open(encoding="utf8") as s:
        for r in csv.DictReader(s):
            events[(r["drug_name_id"], r["supplement_date"])].add(int(r["supplement"].split("-")[1]))

    # (i) all changes, by product entry, by distinct application and date, and by distinct supplement number
    by_product, distinct, triples = collections.Counter(), {}, {}
    for (p, d), nums in events.items():
        appl = index[p]["application"]
        by_product[classify(appl, d, nums, subs)[0]] += 1
        distinct.setdefault((appl, d), set()).update(nums)
        for n in nums:
            triples[(appl, d, n)] = classify(appl, d, {n}, subs)
    print("all changes, product and date", len(events), dict(sorted(by_product.items())))
    c = collections.Counter(classify(a, d, n, subs)[0] for (a, d), n in distinct.items())
    print("all changes, distinct application and date", len(distinct), dict(sorted(c.items())))
    print("all changes, distinct application, date and number", len(triples),
          dict(sorted(collections.Counter(v[0] for v in triples.values()).items())))
    gaps = [abs(v[3]) for v in triples.values() if v[0] == "B"]
    print("  B gaps in days: 1-7", sum(g <= 7 for g in gaps), " 8-29", sum(7 < g < 30 for g in gaps),
          " 30+", sum(g >= 30 for g in gaps))

    # (ii) latest changes
    out = []
    for p, r in sorted(index.items(), key=lambda x: int(x[0])):
        when, nums = r["supplement_date"], events.get((p, r["supplement_date"]), set())
        k, n, d, g, note = classify(r["application"], when, nums, subs)
        shown = day(r["database_updated"])
        out.append({"drug_name_id": p, "drug_name": r["drug_name"], "application": r["application"], "type": r["type"],
                    "supplement": " ".join(f"S-{x}" for x in sorted(nums)), "srlc_date": when, "class": k,
                    "drugsfda_supplement": f"S-{n}" if n != "" else "", "drugsfda_date": d, "days_apart": g,
                    "database_updated": r["database_updated"], "lag_srlc": (shown - day(when)).days,
                    "lag_drugsfda": (shown - day(d)).days if k in "ABN" and d else "", "note": note})
    fields = list(out[0])
    for name, rows in (("crosscheck.csv", out), ("crosscheck_flags.csv", [r for r in out if r["class"] != "A"])):
        with (HERE/name).open("w", newline="", encoding="utf8") as s:
            w = csv.DictWriter(s, fields)
            w.writeheader()
            w.writerows(rows)
    count = lambda rows: dict(sorted(collections.Counter(r["class"] for r in rows).items()))
    print("latest changes", len(out), count(out))
    for t in ("NDA", "BLA"):
        print("  ", t, count([r for r in out if r["type"] == t]))
    print("  A with a second number that does not match:", sum(r["class"] == "A" and "also printed" in r["note"] for r in out))
    b = [r for r in out if r["class"] == "B"]
    print("  B where another supplement has the SrLC date:", sum("another supplement" in r["note"] for r in b))

    slow = [r for r in out if r["lag_srlc"] >= 30]
    print("listed 30 days or more after the SrLC date", len(slow), count(slow))
    for r in slow:
        if r["class"] != "A":
            print("  ", *(r[f] for f in fields), sep=" | ")
    print("lag from Drugs@FDA date still 30 or more, classes A and B:",
          sum(r["class"] in "AB" and r["lag_drugsfda"] >= 30 for r in out),
          " B rows below 30 by SrLC but 30 or more by Drugs@FDA:",
          [r["drug_name"] for r in b if r["lag_srlc"] < 30 <= r["lag_drugsfda"]])
    lag_line("all latest changes, SrLC date", [r["lag_srlc"] for r in out if r["supplement"]])
    lag_line("class A only", [r["lag_srlc"] for r in out if r["class"] == "A"])
    lag_line("A and B, Drugs@FDA date", [r["lag_drugsfda"] for r in out if r["class"] in "AB"])
    print("class B, all latest changes:")
    for r in b:
        print("  ", *(r[f] for f in fields), sep=" | ")

    pool = sorted({(r["application"], r["drugsfda_supplement"]) for r in b})
    pick = sorted(random.Random(20261231).sample(pool, min(12, len(pool))))
    print("letters to read, seed 20261231, from", len(pool), "distinct B supplements:")
    for appl, s in pick:
        row = next(r for r in b if (r["application"], r["drugsfda_supplement"]) == (appl, s))
        print("  ", appl, s, row["drug_name"], row["srlc_date"], row["drugsfda_date"],
              *sorted(letters.get((appl, int(s[2:])), {"no letter link"})), sep=" | ")


if __name__ == "__main__":
    main(sys.argv[1])
