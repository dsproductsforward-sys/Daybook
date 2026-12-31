"""Score every system's answers against the frozen second-round key.  python bench/score_v2.py  (from chronos/)"""
import collections, csv, json
from pathlib import Path

HERE = Path(__file__).parent
SYSTEMS = [("owl", "The ontology under HermiT"), ("sqlstrong", "Strong SQL, written blind (351 lines)"),
           ("valid", "Graph with effective dates only"), ("static", "Graph with no dates")]


def read(path):
    with path.open() as s:
        return {r["question_id"]: r["answer"] for r in csv.DictReader(s)}


def main():
    parts = sorted(HERE.glob("answers_owl_v2_part*.csv"))
    if parts:
        merged = {}
        for p in parts:
            merged.update(read(p))
        with (HERE/"answers_owl_v2.csv").open("w", newline="") as s:
            w = csv.writer(s); w.writerow(["question_id", "answer"])
            w.writerows(sorted(merged.items()))
    key = read(HERE/"key_v2.csv")
    cases = json.loads((HERE/"cases_v2.json").read_text())
    where = {q["id"]: (c["category"], q["ask"]) for c in cases for q in c["questions"]}
    out = {}
    for system, label in SYSTEMS:
        got = read(HERE/f"answers_{system}_v2.csv")
        assert set(got) == set(key), system
        cat, ask, miss = collections.Counter(), collections.Counter(), []
        for q, a in key.items():
            if got[q] == a:
                cat[where[q][0]] += 1; ask[where[q][1]] += 1
            else:
                miss.append((q, where[q][1], a, got[q]))
        unknown = [q for q, a in key.items() if a == "unknown"]
        reject = [q for q, a in key.items() if a == "reject"]
        out[system] = {"label": label, "right": len(key) - len(miss), "of": len(key), "by_category": dict(cat), "by_ask": dict(ask),
                       "unknown_right": sum(got[q] == "unknown" for q in unknown), "unknown_of": len(unknown),
                       "reject_right": sum(got[q] == "reject" for q in reject), "reject_of": len(reject),
                       "first_misses": miss[:25], "miss_kinds": dict(collections.Counter(f"{k}: key {a}, got {g}" for _, k, a, g in miss))}
        print(f"{label:42} {out[system]['right']:5} of {len(key)}   unknown {out[system]['unknown_right']}/{len(unknown)}   reject {out[system]['reject_right']}/{len(reject)}")
    totals = collections.Counter(where[q][0] for q in key)
    out["totals"] = {"by_category": dict(totals), "by_ask": dict(collections.Counter(where[q][1] for q in key))}
    (HERE/"scores_v2.json").write_text(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    main()
