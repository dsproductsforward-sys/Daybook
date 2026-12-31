"""One announcement, many labels: how many menopausal estrogen products show a Boxed Warning change after the
HHS and FDA announcement of November 10, 2025, and how many days after it.

The list of products (which ones are menopausal estrogen therapy) is hormone_class.csv, written by a separate AI
agent on December 31, 2026 from the two files pulled from FDA's Safety-related Labeling Changes database; the rule
it used is in HORMONE_CLASS.md. This script takes only the list from that table and recounts the dates from
srlc_changes.csv, so the count in the paper does not rest on the agent's arithmetic.

    python scale/hormone_class.py
"""
import csv
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
ANNOUNCED = date(2025, 11, 10)


def recount(letter_dates=None):
    """(products, {name: first Boxed Warning change after the announcement}). letter_dates replaces a database date
    with the date on the signed letter, where the two disagree."""
    with (HERE/"hormone_class.csv").open(encoding="utf8") as s:
        listed = {r["drug_name_id"]: r["drug_name"] for r in csv.DictReader(s) if r["group"] in ("estrogen-alone", "combination")}
    changed = {}
    with (HERE/"srlc_changes.csv").open(encoding="utf8") as s:
        for r in csv.DictReader(s):
            if r["drug_name_id"] in listed and r["section"] == "Boxed Warning" and date.fromisoformat(r["supplement_date"]) > ANNOUNCED:
                name = listed[r["drug_name_id"]]
                changed[name] = min(changed.get(name, r["supplement_date"]), r["supplement_date"])
    changed.update({k: v for k, v in (letter_dates or {}).items() if k in changed})
    return len(listed), changed


def gaps(changed):
    return sorted({(date.fromisoformat(d) - ANNOUNCED).days for d in changed.values()})


if __name__ == "__main__":
    products, changed = recount()
    print(len(changed), "of", products, "products; days after the announcement, by the database:", gaps(changed))
    for name, day in sorted(changed.items()):
        print(" ", name, day)
    products, changed = recount({"ENJUVIA": "2026-02-12"})
    print("with Enjuvia dated by its signed letter:", gaps(changed))
