"""Look up each active ingredient of the FDA feed in NLM's MeSH (E-utilities) and keep its descriptor,
tree numbers and pharmacological actions.
Usage: python pull_mesh.py SHARD OF   (reads srlc.csv; writes mesh_partSHARD.csv, resumable)
       python pull_mesh.py --merge OF (names the pharmacological actions and writes mesh.csv)"""
import csv, json, re, subprocess, sys, time, urllib.parse
from pathlib import Path

HERE = Path(__file__).parent
BASE = "https://www.ncbi.nlm.nih.gov/entrez/eutils/"
SALTS = ("HYDROCHLORIDE|DIHYDROCHLORIDE|HYDROBROMIDE|SULFATE|SODIUM|POTASSIUM|CALCIUM|MAGNESIUM|ACETATE|MALEATE|FUMARATE|"
         "HEMIFUMARATE|TARTRATE|BITARTRATE|CITRATE|PHOSPHATE|MESYLATE|BESYLATE|TOSYLATE|SUCCINATE|NITRATE|BROMIDE|"
         "CHLORIDE|DISODIUM|MONOHYDRATE|DIHYDRATE|ANHYDROUS|HEMIHYDRATE|LACTATE|PAMOATE|PROPIONATE|VALERATE|"
         "DIPROPIONATE|FUROATE|MEDOXOMIL|AXETIL|PROXETIL|CILEXETIL|ETEXILATE|MOFETIL|DISOPROXIL|ALAFENAMIDE|"
         "HYCLATE|OXALATE|SACCHARATE|TROMETHAMINE|MEGLUMINE|DECANOATE|ENANTHATE|CYPIONATE|PALMITATE|EXTENDED RELEASE")


def get(path, **params):
    url = BASE + path + "?" + urllib.parse.urlencode({**params, "retmode": "json"})
    for attempt in range(4):
        got = subprocess.run(["curl", "-s", "-m", "40", "-A", "Mozilla/5.0", url], capture_output=True)
        time.sleep(0.36)
        try:
            return json.loads(got.stdout)
        except ValueError:
            time.sleep(2 + 2*attempt)
    return {}


def search(name, field):
    ids = get("esearch.fcgi", db="mesh", term=f'"{name}"[{field}]').get("esearchresult", {}).get("idlist", [])
    return ids[0] if len(ids) == 1 else None


def lookup(name):
    plain = re.sub(r"\s+", " ", re.sub(rf"\b({SALTS})\b", " ", name)).strip()
    for term, how in ((name, "name"), (plain, "base")):
        if term:
            uid = search(term, "MeSH Terms")
            if uid:
                return uid, how
    for term, how in ((name, "substance"), (plain, "substance base")):
        if term:
            uid = search(term, "Supplementary Concept")
            if uid:
                return uid, how
    return None, "not found"


def summary(uid):
    return get("esummary.fcgi", db="mesh", id=uid).get("result", {}).get(str(uid), {})


def names():
    with (HERE/"srlc.csv").open(encoding="utf8") as s:
        return sorted({part.strip().upper() for r in csv.DictReader(s) for part in r["active_ingredient"].split(";") if part.strip()})


def one(name):
    uid, how = lookup(name)
    rec = summary(uid) if uid else {}
    if rec.get("ds_recordtype") == "supplementary-record" or (uid and not rec.get("ds_idxlinks")):
        target = None
        for item in rec.get("ds_headingmappedtolist") or []:
            target = search(re.sub(r"^\*", "", str(item)), "MeSH Terms") or target
        if target:
            parent = summary(target)
            rec = {**parent, "ds_papx": rec.get("ds_papx") or parent.get("ds_papx")}
    trees = [x.get("treenum", "") for x in rec.get("ds_idxlinks", [])]
    return [name, how, rec.get("ds_meshui", ""), (rec.get("ds_meshterms") or [""])[0], "|".join(trees),
            "|".join(str(x) for x in rec.get("ds_papx", []) or [])]


def shard(k, of):
    path = HERE/f"mesh_part{k}.csv"
    done = set()
    if path.exists():
        with path.open(encoding="utf8") as s:
            done = {r[0] for r in csv.reader(s)}
    todo = [n for n in names()[k::of] if n not in done]
    with path.open("a", newline="", encoding="utf8") as s:
        w = csv.writer(s)
        for i, name in enumerate(todo, 1):
            w.writerow(one(name)); s.flush()
            if i % 50 == 0:
                print(k, i, len(todo), flush=True)
    print(k, "done", flush=True)


def merge(of):
    rows = []
    for k in range(of):
        with (HERE/f"mesh_part{k}.csv").open(encoding="utf8") as s:
            rows += list(csv.reader(s))
    rows.sort()
    assert [r[0] for r in rows] == names(), "a shard is incomplete"
    actions = {pa: (summary(pa).get("ds_meshterms") or [""])[0] for pa in sorted({x for r in rows for x in r[5].split("|") if x})}
    with (HERE/"mesh.csv").open("w", newline="", encoding="utf8") as s:
        w = csv.writer(s)
        w.writerow(["ingredient", "matched_by", "mesh_ui", "mesh_name", "tree_numbers", "pharmacological_actions"])
        for r in rows:
            r[5] = "|".join(actions.get(x) or x for x in r[5].split("|") if x)
            w.writerow(r)
    for k in range(of):
        (HERE/f"mesh_part{k}.csv").unlink()
    print(len(rows), "ingredients;", sum(1 for r in rows if r[2]), "with a MeSH record;", sum(1 for r in rows if r[5]), "with a pharmacological action")


if __name__ == "__main__":
    if sys.argv[1] == "--merge":
        merge(int(sys.argv[2]))
    else:
        shard(int(sys.argv[1]), int(sys.argv[2]))
