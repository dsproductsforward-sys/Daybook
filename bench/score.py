"""Score every system against the frozen key.  python bench/score.py [LABEL]   writes bench/scores_<LABEL>.json"""
import collections, csv, json, sys
from pathlib import Path

HERE = Path(__file__).parent
SYSTEMS = ["owl", "sql", "valid", "static"]


def read(name):
    with (HERE/name).open() as s:
        return {r["question_id"]: r["answer"] for r in csv.DictReader(s)}


def main(label):
    cases = json.loads((HERE/"cases.json").read_text())
    parts = sorted(HERE.glob("answers_owl_part*.csv"))
    if parts:
        merged = {}
        for p in parts:
            merged.update(read(p.name)); p.unlink()
        with (HERE/"answers_owl.csv").open("w", newline="") as s:
            w = csv.writer(s); w.writerow(["question_id", "answer"])
            w.writerows((q["id"], merged[q["id"]]) for c in cases for q in c["questions"])
    key = read("key.csv")
    answers = {s: read(f"answers_{s}.csv") for s in SYSTEMS}
    out = {"questions": len(key), "cases": len(cases), "by_system": {}, "by_category": {}, "by_expected": {}, "misses": {}}
    for s in SYSTEMS:
        out["by_system"][s] = sum(answers[s][q] == key[q] for q in key)
        out["misses"][s] = [q for q in key if answers[s][q] != key[q]][:40]
    for c in cases:
        row = out["by_category"].setdefault(c["category"], {"questions": 0, **{s: 0 for s in SYSTEMS}})
        for q in c["questions"]:
            row["questions"] += 1
            for s in SYSTEMS:
                row[s] += answers[s][q["id"]] == key[q["id"]]
    kinds = {q["id"]: q["ask"] for c in cases for q in c["questions"]}
    for q, a in key.items():
        group = "definite (yes, no, accept)" if a in ("yes", "no", "accept") else a
        row = out["by_expected"].setdefault(group, {"questions": 0, **{s: 0 for s in SYSTEMS}})
        row["questions"] += 1
        for s in SYSTEMS:
            row[s] += answers[s][q] == a
    # the dangerous error: a definite answer where the key says unknown or reject
    out["definite_where_key_is_unknown_or_reject"] = {
        s: sum(key[q] in ("unknown", "reject") and answers[s][q] in ("yes", "no", "accept") for q in key) for s in SYSTEMS}
    out["key_counts_by_kind"] = {k: dict(collections.Counter(key[q] for q in key if kinds[q] == k)) for k in sorted(set(kinds.values()))}
    (HERE/f"scores_{label}.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "misses"}, indent=1))
    print("owl misses:", out["misses"]["owl"][:20])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "run")
