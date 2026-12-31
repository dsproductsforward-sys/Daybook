"""Pull FDA's Safety-related Labeling Changes (SrLC) database, one request per label section and year.
Public FDA data: https://www.accessdata.fda.gov/scripts/cder/safetylabelingchanges/
Usage: python pull_srlc.py RAW_DIR   (writes srlc.csv next to this script and PULL.txt with the date)"""
import csv, datetime, html, re, subprocess, sys, time
from pathlib import Path

URL = "https://www.accessdata.fda.gov/scripts/cder/safetylabelingchanges/index.cfm?event=searchResult.page"
SECTIONS = ["BW", "C", "WP", "AR", "DI", "USP", "MG"]
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
HERE = Path(__file__).parent


def fetch(raw, section, year):
    out = raw/f"{section}_{year}.html"
    if not out.exists() or out.stat().st_size < 5000:
        data = f"date_range_from=01%2F01%2F{year}&date_range_to=12%2F31%2F{year}&section={section}&Datesearch="
        subprocess.run(["curl", "-sL", "-m", "180", "-A", UA, "-o", str(out), "-X", "POST", URL, "--data", data], check=True)
        time.sleep(1)
    return out.read_text(encoding="utf8", errors="replace")


def rows(page):
    i = page.find('id="example"')
    if i < 0:
        return None
    table = page[i:page.find("</table>", i)]
    found = []
    for tr in re.findall(r"<tr.*?</tr>", table, flags=re.S)[1:]:
        cells = [html.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", tr, flags=re.S)]
        ident = re.search(r"DrugNameID=(\d+)", tr)
        if len(cells) >= 6 and ident:
            found.append([ident.group(1)] + [re.sub(r"\s+", " ", c) for c in cells[:6]])
    return found


def iso(mdy):
    m, d, y = mdy.split("/")
    return f"{y}-{m}-{d}"


def main(raw):
    raw.mkdir(parents=True, exist_ok=True)
    this_year = datetime.date.today().year
    out = []
    for section in SECTIONS:
        for year in range(2016, this_year + 1):
            got = rows(fetch(raw, section, year))
            if got is None:
                print("no result table", section, year)
                continue
            print(section, year, len(got))
            for ident, name, ingredient, appl, kind, supp, updated in got:
                out.append([ident, name, ingredient, appl, kind, iso(supp), iso(updated), section])
    with (HERE/"srlc.csv").open("w", newline="", encoding="utf8") as s:
        w = csv.writer(s)
        w.writerow(["drug_name_id", "drug_name", "active_ingredient", "application", "type", "supplement_date", "database_updated", "section"])
        w.writerows(sorted(out, key=lambda r: (r[5], r[3], r[7])))
    (HERE/"PULL.txt").write_text(f"Pulled {datetime.datetime.utcnow().isoformat(timespec='seconds')}Z from {URL}\n{len(out)} rows\n")
    print(len(out), "rows")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
