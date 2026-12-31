"""Pull every product's detail page from FDA's Safety-related Labeling Changes database and keep,
for each approved supplement, its date and the label sections and subsections that changed.
Usage: python pull_details.py   (reads srlc.csv for the product list; writes srlc_changes.csv)"""
import concurrent.futures as cf, csv, html, re, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).parent
URL = "https://www.accessdata.fda.gov/scripts/cder/safetylabelingchanges/index.cfm?event=searchdetail.page&DrugNameID="
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
TOKEN = re.compile(
    r'<h3[^>]*accordion-header[^>]*>\s*(?P<date>\d\d/\d\d/\d{4})</a>\s*<small>\((?P<sub>[^)]*)\)</small>'
    r'|<h4>(?P<section>.*?)</h4>'
    r'|<strong>(?P<title>[^<]{1,300})</strong>\s*<div style="background-color:#fff; margin-left:15px',
    re.S)


def clean(text):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", text))).strip()


def parse(page):
    start = page.find('id="accordion"')
    if start < 0:
        return None
    out, day, sub, section = [], None, None, None
    for m in TOKEN.finditer(page, start):
        if m.group("date"):
            mm, dd, yy = m.group("date").split("/")
            day, sub, section = f"{yy}-{mm}-{dd}", clean(m.group("sub")), None
        elif m.group("section") is not None and day:
            section = clean(m.group("section"))
            out.append([day, sub, section, ""])
        elif m.group("title") and day and section:
            out.append([day, sub, section, clean(m.group("title"))])
    return out


def fetch(ident):
    for attempt in range(4):
        got = subprocess.run(["curl", "-sL", "-m", "120", "-A", UA, URL + ident], capture_output=True)
        page = got.stdout.decode("utf8", errors="replace")
        rows = parse(page)
        if rows is not None:
            return ident, rows
        time.sleep(2 + 3*attempt)
    return ident, None


def main():
    with (HERE/"srlc.csv").open(encoding="utf8") as s:
        ids = sorted({r["drug_name_id"] for r in csv.DictReader(s)}, key=int)
    if sys.argv[1:]:
        ids = sys.argv[1:]
    done, failed = [], []
    with cf.ThreadPoolExecutor(4) as pool:
        for n, (ident, rows) in enumerate(pool.map(fetch, ids), 1):
            if rows is None:
                failed.append(ident)
            else:
                done += [[ident] + r for r in rows]
            if n % 200 == 0:
                print(n, len(done), len(failed), flush=True)
    name = "srlc_changes.csv" if not sys.argv[1:] else "sample_changes.csv"
    with (HERE/name).open("w", newline="", encoding="utf8") as s:
        w = csv.writer(s)
        w.writerow(["drug_name_id", "supplement_date", "supplement", "section", "subsection"])
        w.writerows(done)
    print(len(ids), "products", len(done), "rows", "failed:", " ".join(failed) or "none", flush=True)


if __name__ == "__main__":
    main()
