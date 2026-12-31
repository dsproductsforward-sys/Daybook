"""Answer key solver, written from SPEC.md alone. Reads cases.json, writes key.csv (both beside this file)."""
import csv
import json
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
BY, AFTER, UNPLACED = "by", "after", "unplaced"
# every field that holds a date, by record type (rule 1 looks at all of them)
DATE_FIELDS = {
    "findings": ("public",),
    "entries": ("opened",),
    "notices": ("public", "recorded"),
    "approvals": ("effective", "recorded"),
    "states": ("begins", "ends"),
}


class Case:
    def __init__(self, case):
        self.c = case
        self.days = {k: date.fromisoformat(v) for k, v in case["days"].items()}
        self.findings = {f["id"]: f for f in case["findings"]}
        self.entries = {e["id"]: e for e in case["entries"]}
        self.notices = {n["id"]: n for n in case["notices"]}
        self.approvals = {a["id"]: a for a in case["approvals"]}
        self.states = {s["id"]: s for s in case["states"]}

    # --- placing a date -------------------------------------------------
    def limits(self, name, c):
        """(not_after is by, not_before is after) for a bounded day."""
        b = self.c["bounded"][name]
        lo, hi = b.get("not_before"), b.get("not_after")
        return (hi is not None and self.days[hi] <= c,
                lo is not None and self.days[lo] > c)

    def place(self, value, c):
        if value is None:
            return UNPLACED
        if isinstance(value, list):
            # Rule 1 rejects such a file on every day, so this is never needed.
            raise ValueError("two-day value reached placement")
        if value in self.days:
            return BY if self.days[value] <= c else AFTER
        is_by, is_after = self.limits(value, c)
        if is_by and is_after:
            raise ValueError("contradictory bounded day reached placement")  # rule 6 rejects
        return BY if is_by else AFTER if is_after else UNPLACED

    # --- file -----------------------------------------------------------
    def reject_rules(self, c):
        """Numbers of the reject rules that hold on day c."""
        k, hit = self.c, set()
        for kind, fields in DATE_FIELDS.items():
            for rec in k[kind]:
                for f in fields:
                    v = rec[f]
                    if isinstance(v, list) and len({self.days[x] for x in v}) > 1:
                        hit.add(1)
        if any(n["current"] and n["corrected_by"] is not None for n in k["notices"]):
            hit.add(2)
        if any(s["open"] and s["ends"] is not None for s in k["states"]):
            hit.add(3)
        for a, b in k["independent"]:
            ta, tb = self.findings[a].get("trial"), self.findings[b].get("trial")
            if ta is not None and ta == tb:
                hit.add(5)
        if any(all(self.limits(name, c)) for name in k["bounded"]):
            hit.add(6)
        if any(a["also_notice"] for a in k["approvals"]):
            hit.add(7)
        if hit & {1, 6}:
            return hit  # already rejected; placement below may be undefined
        for s in k["states"]:
            if self.place(s["ends"], c) == BY and self.place(s["begins"], c) == AFTER:
                hit.add(4)
        for e in k["entries"]:
            if self.place(e["opened"], c) == BY and any(
                    self.place(self.findings[f]["public"], c) == AFTER for f in e["relies_on"]):
                hit.add(8)
        return hit

    # --- notices --------------------------------------------------------
    def notice(self, n, c):
        pub, rec = self.place(n["public"], c), self.place(n["recorded"], c)
        cor = None
        if n["corrected_by"] is not None:
            cor = self.place(self.notices[n["corrected_by"]]["recorded"], c)
        if pub == AFTER or rec == AFTER or cor == BY:
            return "out"
        if pub == BY and rec == BY and (n["current"] or cor == AFTER):
            return "counts"
        return "undetermined"

    def statuses(self, finding_id, c):
        return [self.notice(n, c) for n in self.c["notices"] if n["revises"] == finding_id]

    def finding_by(self, finding_id, c):
        return self.place(self.findings[finding_id]["public"], c) == BY

    # --- questions ------------------------------------------------------
    def review(self, about, c):
        e = self.entries[about]
        opened = self.place(e["opened"], c)
        if opened == AFTER:
            return "no"
        if opened == BY and any(self.finding_by(f, c) and "counts" in self.statuses(f, c)
                                for f in e["relies_on"]):
            return "yes"
        if all(s == "out" for f in e["relies_on"] for s in self.statuses(f, c)):
            return "no"
        return "unknown"

    def supported(self, about, c):
        if self.review(about, c) != "yes":
            return "no"
        for g in self.entries[about]["relies_on"]:
            if not self.finding_by(g, c) or any(s != "out" for s in self.statuses(g, c)):
                continue
            for pair in self.c["independent"]:
                if g in pair:
                    f = pair[1] if pair[0] == g else pair[0]
                    if self.finding_by(f, c) and "counts" in self.statuses(f, c):
                        return "yes"
        return "no"

    def holds(self, about, c):
        s = self.states[about]
        begins, ends = self.place(s["begins"], c), self.place(s["ends"], c)
        if begins == BY and (s["open"] or ends == AFTER):
            return "yes"
        if ends == BY or begins == AFTER:
            return "no"
        return "unknown"

    def unlisted(self, about, c):
        a = self.approvals[about]
        eff, rec = self.place(a["effective"], c), self.place(a["recorded"], c)
        if eff == BY and rec == AFTER:
            return "yes"
        if eff == AFTER or rec == BY:
            return "no"
        return "unknown"

    def answer(self, q):
        c = self.days[q["day"]]
        rejected = bool(self.reject_rules(c))
        if q["ask"] == "file":
            return "reject" if rejected else "accept"
        if rejected:
            return "reject"
        return {"review": self.review, "supported": self.supported,
                "holds": self.holds, "unlisted": self.unlisted}[q["ask"]](q["about"], c)


def main():
    cases = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
    with open(HERE / "key.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["question_id", "answer"])
        for case in cases:
            solver = Case(case)
            for q in case["questions"]:
                w.writerow([q["id"], solver.answer(q)])


if __name__ == "__main__":
    main()
