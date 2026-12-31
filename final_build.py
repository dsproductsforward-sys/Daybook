"""Build the entry from two source files: final/paper.md (the paper) and final/ontology.ttl (the ontology).

Edit those two files only, then run from chronos/:

    python final_build.py final              # writes final/<NAME>.pdf and final/<NAME>.ttl
    python final_build.py final --verify     # rebuilds and compares, writing nothing
    python final_build.py final --ontology   # the ontology and its checks only, no paper
    python check_profile.py final/<NAME>.ttl

The earlier editions stay frozen with their own tests (frozen/). Nothing here submits anything.
Patrick releases the files himself.
"""
import datetime as dt
import argparse
import csv
import hashlib
import json
import re
import sys
from io import BytesIO
from pathlib import Path

import fitz
import rdflib as rdf
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Flowable, Preformatted, Table, TableStyle

import proof
import asof


def embed_fonts():
    """Embed the typefaces so the PDF looks the same on every screen.
    Liberation Sans and Mono (SIL Open Font License) have the same letter widths as the standard
    Helvetica and Courier, so the layout does not move. Without the files the standard names are used."""
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    folder = Path("/usr/share/fonts/truetype/liberation")
    faces = (("Helvetica", "LiberationSans-Regular"), ("Helvetica-Bold", "LiberationSans-Bold"),
             ("Helvetica-Oblique", "LiberationSans-Italic"), ("Helvetica-BoldOblique", "LiberationSans-BoldItalic"),
             ("Courier", "LiberationMono-Regular"))
    if not all((folder / (f + ".ttf")).exists() for _, f in faces):
        print("typefaces not embedded: Liberation fonts not found")
        return False
    for name, f in faces:
        pdfmetrics.registerFont(TTFont(name, str(folder / (f + ".ttf"))))
    pdfmetrics.registerFontFamily("Helvetica", normal="Helvetica", bold="Helvetica-Bold",
                                  italic="Helvetica-Oblique", boldItalic="Helvetica-BoldOblique")
    return True


FONTS_INSIDE = embed_fonts()

HERE = Path(__file__).resolve().parent
NAME = "Daybook"          # chosen by the entrant on Dec 31, 2026 (D251). The repository folder keeps the working name.
VERSION = "2.3.0"
REFERENCES = 26
PDF_TITLE = NAME + " | What was known that day, and what was already in effect?"
AUTHOR = "Patrick Durkin"
FOOT_LEFT = "NIH It's About Time Challenge     /     Phase 1"
FOOT_RIGHT = "Companion ontology v" + VERSION
# One scoresheet row per page. Page 1 of the paper lists the same mapping.
TITLES = ["The question",
          "Temporal modeling  ·  Up to three days per change",
          "Temporal modeling  ·  What changed",
          "Correctness  ·  The future removed",
          "Temporal modeling  ·  Two more orders",
          "Workflow impact  ·  Committee action",
          "Ontology rigor  ·  Temporal inference",
          "Correctness  ·  Ten kinds of trouble",
          "Feasibility  ·  FDA's database",
          "References"]
STARTS = ["# {{NAME}}", "## Worked example", "### 3.", "### 4.", "### 5.",
          "### 6.", "### 7.", "### 8.", "### 9.", "## References"]
WIDTHS = {"Criterion": [112, 352, 56], "End of day": [94, 226, 200], "Date": [92, 220, 208],
          "Aug 2020": [76, 88, 128, 228], "Item": [112, 204, 204], "Axiom": [66, 150, 304],
          "Kind of trouble": [170, 76, 70, 50, 84, 70], "Question": [150, 370]}
TROUBLE = [("future-information leakage", "Later evidence cited early"), ("delayed publication", "Delayed publication"),
           ("retrospective corrections", "Corrections after the fact"), ("contradictory records", "Contradictory records"),
           ("missing information", "Missing information"), ("ambiguous dates", "Dates only within limits"),
           ("independent corroboration", "Independent corroboration"), ("duplicate evidence", "Duplicate evidence"),
           ("expired validity", "Expired validity"), ("regulatory reversals", "Regulatory reversals"),
           ("cut copy", "Copies cut to one day")]
SOURCE = HERE/"final/ontology.ttl"
MARK = "# === RECORDS ===\n"
FEED_URL = "https://www.accessdata.fda.gov/scripts/cder/safetylabelingchanges/index.cfm?event=searchdetail.page&DrugNameID="
# Outside identifiers, written as Biolink Model 4.6.0 writes them (RXCUI, MESH, ncats.drug) or as OBO does (ChEBI).
IDS = {"RxNorm": "https://bioregistry.io/rxnorm:", "ChEBI": "http://purl.obolibrary.org/obo/CHEBI_",
       "MeSH": "http://id.nlm.nih.gov/mesh/", "UNII": "https://drugs.ncats.io/drug/"}
# Invented cases copied in from the second-round test set, so the file shows every kind of answer on its own.
EMBEDDED = ("retr-027", "inde-073", "inde-075", "ambi-069")   # by rule: see synthetic_block
ASKS = asof.ASKS


def _source():
    text = SOURCE.read_text(encoding="utf8").replace("{{VERSION}}", VERSION).replace("{{NAME}}", NAME)
    proof.require(text.count(MARK) == 1, "records marker")
    return text.split(MARK)


def core():
    """The schema alone: classes, properties and rules, no records. The test harnesses add their own records."""
    return _source()[0]


def identifiers():
    """Verified identifiers by brand name: (scheme, id, exact?, name at source) from final/identifiers.csv."""
    out = {}
    with (HERE/"final/identifiers.csv").open(encoding="utf8") as s:
        for r in csv.DictReader(s):
            if r["kind"] == "drug" and r["status"] == "VERIFIED" and r["scheme"] in IDS and r["id"]:
                out.setdefault(r["name"].split(" (")[0].lower(), []).append(
                    (r["scheme"], r["id"], r["match"] == "exact", r["label_at_source"]))
    return out


_iri = lambda scheme, i: f"<{IDS[scheme]}{i.split(':')[-1]}>"
RECORD_FIRST = ("UNII", "RxNorm", "ChEBI", "MeSH")    # the ingredient record: FDA's substance record where the label prints one
MIXTURES = {"8L6LAK9BTR"}                             # synthetic conjugated estrogens B: a mixture, not one molecular entity


def ingredient(rows):
    """The one outside record a product's ingredient points to, and the other vocabularies' identifiers of that
    same substance: (record, exact matches, name at source), or None."""
    exact = [(s, i, label) for s, i, e, label in rows if e]
    for scheme in RECORD_FIRST:
        for s, i, label in exact:
            if s == scheme:
                return _iri(s, i), sorted({_iri(a, b) for a, b, _ in exact} - {_iri(s, i)}), f"{label.lower()} ({s} {i})"
    return None


def links(rows):
    """Turtle for a drug's active ingredient: one outside record, and its base when a vocabulary has no salt."""
    node = ingredient(rows)
    exact = {_iri(s, i) for s, i, e, _ in rows if e}
    base = sorted({_iri(s, i) for s, i, e, _ in rows if not e} - exact)
    return ((" ;\n  bl:has_active_ingredient " + node[0] if node else "")
            + (" ;\n  :activeMoiety " + ", ".join(base) if base else ""))


def ingredient_block(text):
    """Each ingredient record a product loaded by script points to, declared once as an individual and typed
    with Biolink's class, with the other vocabularies' identifiers of the same substance as exact matches. Two
    products that point to one record are joined by the reasoner."""
    graph = rdf.Graph().parse(data=text, format="turtle")
    declared = {str(s) for s in graph.subjects(rdf.RDF.type, rdf.OWL.NamedIndividual)}
    found = {}
    for rows in identifiers().values():
        node = ingredient(rows)
        if node and node[0].strip("<>") not in declared and (None, asof.INGREDIENT, rdf.URIRef(node[0].strip("<>"))) in graph:
            found.setdefault(node[0], [set(), node[2]])[0].update(node[1])
    kind = lambda i: "bl:ChemicalMixture" if i.strip("<>").rsplit("/", 1)[-1] in MIXTURES else "bl:MolecularEntity"
    return ("\n# Ingredient records of the products loaded by script (written by the build from final/identifiers.csv).\n"
            + "\n".join(f'{i} a owl:NamedIndividual, {kind(i)} ; rdfs:label "{label}"'
                        + (" ;\n  skos:exactMatch " + ", ".join(sorted(same)) if same else "") + " ."
                        for i, (same, label) in sorted(found.items())) + "\n")


def feed_sample():
    """Fourteen products from FDA's feed, by rule: among products whose latest change has both dates in order and
    touched the Boxed Warning, the twelve listed most recently (ties: higher product number first); the most
    recently listed one that took 30 days or more by the database's own dates; and the most recently listed one
    that took 30 days or more whose date Drugs@FDA confirms (scale/crosscheck.csv, class A)."""
    import scale_case as sc
    index, events, _ = sc.load()
    with (HERE/"scale/crosscheck.csv").open(encoding="utf8") as s:
        confirmed = {r["drug_name_id"] for r in csv.DictReader(s) if r["class"] == "A"}
    lag = lambda p: (sc.day(index[p]["database_updated"]) - sc.day(index[p]["supplement_date"])).days
    pool = [p for p in sc.eligible(index, events) if "BW" in events[(p, index[p]["supplement_date"])]]
    pool.sort(key=lambda p: (index[p]["database_updated"], int(p)), reverse=True)
    slow = next(p for p in pool if lag(p) >= 30)
    slow_confirmed = next(p for p in pool if lag(p) >= 30 and p in confirmed)
    corrected = {s.split("#")[-1][4:] for s in re.findall(r":corrects :(feed\d+)", _source()[1])}
    proof.require(slow in corrected and slow_confirmed not in corrected, "feed sample rule")
    known = identifiers()
    out = ["\n# ---------------------------------------------------------------------------------------------",
           "# 11. Fourteen products from FDA's Safety-related Labeling Changes database, loaded by script, no hand curation.",
           "#     Rule: latest change has both dates in order and touched the Boxed Warning; the twelve listed most recently;",
           "#     the most recently listed one that took 30 days or more by the database's own dates (Enjuvia, whose",
           "#     database date a signed letter then showed to be wrong: section 10); and the most recently listed one",
           "#     that took 30 days or more whose date Drugs@FDA confirms (Opsynvi; we also read its signed letter).",
           "#     Each approval carries two days: signed (effectiveOn) and shown by the database (recordedOn).",
           "#     The days between the two (daysToListing) are written by the build, in section 15.",
           "#     The products were chosen by this rule before the hormone-therapy records of section 9 were curated.",
           "#     Ingredient identifiers were added from a table checked at source by an AI agent.",
           "# ---------------------------------------------------------------------------------------------"]
    for p in sorted(set(pool[:12]) | {slow, slow_confirmed}, key=int):
        r = index[p]
        signed, listed = r["supplement_date"], r["database_updated"]
        tag = lambda iso: ":d" + iso.replace("-", "")
        brand = r["drug_name"].title()
        sections = ", ".join(sorted(events[(p, signed)]))
        keyed = "" if p in corrected else f' ;\n  :keyed "{signed} unlisted yes", "{listed} unlisted no"'
        out.append(f':feed{p}drug a owl:NamedIndividual, :Drug ; rdfs:label "{brand} ({r["active_ingredient"].lower()})" ; '
                   f':dataKind "FDA feed, loaded by script"{links(known.get(brand.lower(), []))} .')
        out.append(f':feed{p} a owl:NamedIndividual, :Approval ; :aboutDrug :feed{p}drug ; :effectiveOn {tag(signed)} ; '
                   f':recordedOn {tag(listed)} ;\n  rdfs:label "{r["type"]} {r["application"]} '
                   f'labeling supplement, sections {sections}" ; rdfs:seeAlso <{FEED_URL}{p}> ;\n  '
                   f':dataKind "FDA feed, loaded by script"{keyed} .')
    return "\n".join(out) + "\n"


def synthetic_block():
    """Invented cases from the second-round test set (bench/), copied in so the file itself shows a correction
    chain, an independent second finding and an announcement ahead of its approval. Expected answers: frozen key."""
    sys.path.insert(0, str(HERE/"bench"))
    import run_v2 as bench
    cases = {c["id"]: c for c in bench.cases()}
    with (HERE/"bench/key_v2.csv").open() as s:
        key = {r["question_id"]: r["answer"] for r in csv.DictReader(s)}
    g = rdf.Graph()
    g.bind("", asof.N); g.bind("time", asof.TIME); g.bind("owl", rdf.OWL); g.bind("xsd", rdf.XSD)
    for cid in EMBEDDED:
        c = cases[cid]
        proof.require(all(n["current"] or n["corrected_by"] for n in c["notices"]), cid + ": a record leaves its corrections open")
        part, name = bench.owl_graph(rdf.Graph(), c, closed=False)
        for t in part:
            if t[1] != asof.TIME.before:
                g.add(t)
        drug = asof.N["c_" + cid.replace("-", "_") + "_drug"]      # every record names its drug: an invented one
        for t in ((drug, rdf.RDF.type, rdf.OWL.NamedIndividual), (drug, rdf.RDF.type, asof.N.Drug),
                  (drug, rdf.RDFS.label, rdf.Literal("Invented medicine of case " + cid))):
            g.add(t)
        for kind in ("Finding", "Entry", "Change", "Approval", "State"):
            for s in set(part.subjects(rdf.RDF.type, asof.N[kind])):
                g.add((s, asof.N.aboutDrug, drug))
        for s in set(part.subjects(rdf.RDF.type, rdf.OWL.NamedIndividual)) | {drug}:
            g.add((s, asof.N.dataKind, rdf.Literal("synthetic")))
        for q in c["questions"]:
            if q["ask"] != "file":
                proof.require(key[q["id"]] != "reject", cid + ": embedded case is rejected on a question day")
                g.add((name(q["about"]), asof.N.keyed, rdf.Literal(f'{c["days"][q["day"]]} {q["ask"]} {key[q["id"]]}')))
    body = "\n".join(l for l in g.serialize(format="turtle").splitlines() if not l.startswith("@prefix"))
    return ("\n# ---------------------------------------------------------------------------------------------\n"
            "# 12. INVENTED cases with dates after the year 2100, from the synthetic test set. They describe no real drug.\n"
            "#     Their days come after every real day, and none of their records touches a real record.\n"
            "# ---------------------------------------------------------------------------------------------\n"
            + body.strip() + "\n")


def calendar(text):
    """A day marker for every real day named above or in an expected answer, and the order of all days."""
    isos = {f"{m[:4]}-{m[4:6]}-{m[6:]}" for m in re.findall(r":d(\d{8})\b", text)}
    isos |= {m for m in re.findall(r'"(\d{4}-\d\d-\d\d) (?:%s) (?:yes|no|unknown)"' % "|".join(ASKS), text) if m < "2100"}
    out = ["\n# ---------------------------------------------------------------------------------------------",
           "# 13. The calendar: one marker per day used above, then the order of the days. Written by the build.",
           "# ---------------------------------------------------------------------------------------------"]
    out += [f':d{iso.replace("-", "")} a owl:NamedIndividual, :Day ; :isoDay "{iso}" .' for iso in sorted(isos)]
    g = rdf.Graph().parse(data=text + "\n".join(out), format="turtle")
    known = asof.days(g)
    order = [known[k] for k in sorted(known)]
    out += [f"{asof.name(a)} time:before {asof.name(b)} ." for a, b in zip(order, order[1:])]
    return "\n".join(out) + "\n"


def bare():
    """Schema and records with no closure statements: what the cut works on."""
    schema, curated = _source()
    data = curated + feed_sample() + synthetic_block()
    data += ingredient_block(schema + data)
    return schema + data + calendar(schema + data)


def ontology():
    """The supplied file: schema, records, calendar, the closure and integrity statements written from its own
    links, and the script that re-derives its expected answers."""
    text = bare()
    graph = rdf.Graph().parse(data=text, format="turtle")
    asof.check_records(graph)
    import inspect
    script = (HERE/"final/selfcheck.py").read_text(encoding="utf8").replace("# {{SEAL}}\n", inspect.getsource(asof.seal))
    proof.require("def seal(g)" in script, "the self-check must carry the seal")
    text = (text + "\n# ---------------------------------------------------------------------------------------------\n"
            "# 14. Closure statements, written by the build from the links above. OWL assumes a file may be incomplete;\n"
            "#     these lines say where this one is complete.\n"
            "# ---------------------------------------------------------------------------------------------\n"
            + asof.closure_text(graph)
            + "\n# 15. Integrity statements, one per record. They hold on every day, whichever day is selected.\n"
            + asof.integrity_text(graph)
            + "\n# Days from signature to listing, for every approval that carries both days.\n"
            + asof.listing_text(graph)
            + "\n# 16. The file's own test. Save this text as selfcheck.py and run:  python selfcheck.py THIS_FILE\n"
            + "<urn:uuid:a30f19d8-01d1-4c3f-8472-50c89c549a76> :selfCheck " + rdf.Literal(script).n3() + " .\n"
            + "\n# 17. The file's own builder. Save this text as rebuild.py and run:  python rebuild.py THIS_FILE NEW_FILE\n"
            + "<urn:uuid:a30f19d8-01d1-4c3f-8472-50c89c549a76> :buildScript " + rdf.Literal(build_script()).n3() + " .\n"
            + "\n# 18. The file's own future-removal test. Save this text as leaktest.py and run:  python leaktest.py THIS_FILE\n"
            + "<urn:uuid:a30f19d8-01d1-4c3f-8472-50c89c549a76> :leakTest " + rdf.Literal(leak_script()).n3() + " .\n")
    return (text + "\n# 19. The seal: a fingerprint of every plain statement above. The three scripts recompute it before they answer.\n"
            + '<urn:uuid:a30f19d8-01d1-4c3f-8472-50c89c549a76> :sealed "'
            + asof.seal(rdf.Graph().parse(data=text, format="turtle")) + '" .\n')


def build_script():
    """The program that writes the order of days and the closing statements, as one standalone script assembled
    from the functions this build itself runs (asof.py), so the supplied file carries its own builder."""
    import inspect
    parts = [inspect.getsource(f) for f in (asof.days, asof.check_order, asof._only, asof._kind, asof.closure_text,
                                            asof.integrity_text, asof.listing_text, asof.strip, asof.order,
                                            asof.check_records, asof.seal)]
    return ((HERE/"final/rebuild_head.py").read_text(encoding="utf8") + "\n\n" + "\n\n".join(parts) + "\n\n"
            + (HERE/"final/rebuild_tail.py").read_text(encoding="utf8"))


def leak_script():
    """The future-removal test as one standalone script, assembled from the functions this build itself runs."""
    import inspect, pprint
    parts = [inspect.getsource(f) for f in (asof.days, asof.select, asof._only, asof._kind, asof.closure_text,
                                            asof.integrity_text, asof.listing_text, asof.strip, asof.order, asof.closures,
                                            asof.cut, asof.cut_signed, asof._without, asof.seal)]
    asks = "ASKS = " + pprint.pformat(asof.ASKS, width=118, sort_dicts=False)
    return ((HERE/"final/leaktest_head.py").read_text(encoding="utf8") + asks + "\n\n\n" + "\n\n".join(parts) + "\n\n"
            + (HERE/"final/leaktest_tail.py").read_text(encoding="utf8"))


def run_carried(ttl, prop, *arguments):
    """Run a script the supplied file carries, exactly as a reader would: saved to an empty folder, own process."""
    import os, subprocess, tempfile, time
    script = next(str(o) for o in rdf.Graph().parse(data=ttl, format="turtle").objects(None, asof.N[prop]))
    env = {k: v for k, v in os.environ.items() if k not in ("JAVA_TOOL_OPTIONS", "_JAVA_OPTIONS")}
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp)/"script.py").write_text(script, encoding="utf8")
        (Path(tmp)/"file.ttl").write_text(ttl, encoding="utf8")
        start = time.time()
        run = subprocess.run([sys.executable, "script.py", "file.ttl", *arguments], cwd=tmp, env=env, capture_output=True, text=True)
        seconds = round(time.time() - start)
    out = run.stdout.strip().splitlines()
    proof.require(run.returncode == 0 and out, prop + " failed: " + run.stderr[-600:])
    return out, seconds


def check_rebuild(ttl):
    """The builder carried in the file, run as a stranger would run it. It must reproduce the supplied file
    exactly; and a notice added by hand must be refused before a rebuild and answered correctly after one."""
    import subprocess, tempfile
    from rdflib.compare import to_isomorphic
    g = rdf.Graph().parse(data=ttl, format="turtle")
    script = str(g.value(rdf.URIRef("urn:uuid:a30f19d8-01d1-4c3f-8472-50c89c549a76"), asof.N.buildScript))
    added = ('\n:d20200901 a owl:NamedIndividual, :Day ; :isoDay "2020-09-01" .\n'
             ':addedByHand a owl:NamedIndividual, :Change ; :aboutDrug :rosiglitazone ; :publicOn :d20200901 ; '
             ':recordedOn :d20200901 ; :revises :boxBasis ; rdfs:label "a notice added by hand, for this test only" .\n')
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        (tmp/"rebuild.py").write_text(script, encoding="utf8")
        (tmp/"in.ttl").write_text(ttl, encoding="utf8")
        (tmp/"plus.ttl").write_text(ttl + added, encoding="utf8")
        for a, b in (("in.ttl", "out.ttl"), ("plus.ttl", "plus_out.ttl")):
            subprocess.run([sys.executable, "-I", str(tmp/"rebuild.py"), str(tmp/a), str(tmp/b)], check=True, capture_output=True)
        again = rdf.Graph().parse(tmp/"out.ttl", format="turtle")
        raw = rdf.Graph().parse(tmp/"plus.ttl", format="turtle")
        plus = rdf.Graph().parse(tmp/"plus_out.ttl", format="turtle")
    proof.require(to_isomorphic(g) == to_isomorphic(again), "the builder in the file does not reproduce the file")
    delays = len(set(again.subject_objects(asof.N.daysToListing)))
    proof.require(delays >= 20 and not re.search(r":daysToListing \d", bare()), "listing delays must come from the builder")
    try:
        asof.classify(raw, ["Entry"])
    except asof.Inconsistent:
        pass
    else:
        raise ValueError("a notice added by hand was accepted without a rebuild")
    before, after = asof.ask(plus, "2020-08-26", ["ReviewByCutoff", "NoTriggerByCutoff"]), asof.ask(plus, "2020-09-01", ["ReviewByCutoff", "NoTriggerByCutoff"])
    proof.require("warning" in before["NoTriggerByCutoff"] and "warning" in after["ReviewByCutoff"]
                  and "riskMention" in after["NoTriggerByCutoff"], "rebuilt file gives the wrong answers for the added notice")
    print("the builder carried in the file reproduces the file exactly; a notice added by hand is refused before a "
          "rebuild and, after one, reopens the entry it targets from its own day")


def time_selftest():
    """Run the two tests the supplied file carries, exactly as a reader would, and record how long each took."""
    import os
    ttl = ontology()
    def words(seconds):
        """Whole minutes in words, as the paper states them."""
        minutes = round(seconds / 60)
        ones = ["", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen",
                "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
        proof.require(minutes < 60, "a carried test took an hour or more")
        if minutes < 20:
            return ones[minutes] or "under one"
        return ["twenty", "thirty", "forty", "fifty"][minutes // 10 - 2] + ("-" + ones[minutes % 10] if minutes % 10 else "")
    out, seconds = run_carried(ttl, "selfCheck")
    same, differ = (int(n) for n in re.match(r"(\d+) expected answers re-derived, (\d+) differ", out[-1]).groups())
    record = {"version": VERSION, "sha256": hashlib.sha256(ttl.encode()).hexdigest(), "seconds": seconds,
              "minutes_words": words(seconds), "same": same, "differ": differ, "cores": os.cpu_count(), "said": out[-1]}
    out, seconds = run_carried(ttl, "leakTest")
    kept, moved, days = (int(n) for n in re.match(r"(\d+) answers unchanged, (\d+) moved, with the future removed on (\d+) days", out[-1]).groups())
    no, unknown, yes = (int(n) for n in re.match(r"(\d+) answers about records that did not yet exist .*\(no\), (\d+) unknown, (\d+) yes", out[-2]).groups())
    proof.require(yes == 0, "the whole file says yes about a record that did not yet exist on the day")
    record.update({"leak_seconds": seconds, "leak_minutes_words": words(seconds), "leak_same": kept, "leak_moved": moved,
                   "leak_days": days, "leak_later_no": no, "leak_later_unknown": unknown, "leak_said": "\n".join(out[-6:])})
    (HERE/"final/selftest.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf8")
    print(record)


def embedding_words():
    result = json.loads((HERE/"scale/embedding.json").read_text(encoding="utf8"))
    overlap = json.loads((HERE/"scale/embedding_overlap.json").read_text(encoding="utf8"))   # counted after the test, not planned
    rand, shown = result["random_mean"], result["by_day_shown_mean"]
    pct = lambda share: f"{100 * share:.1f}%"
    proof.require(shown["hits10"] < shown["counting_hits10"] < rand["hits10"] / 5,
                  "the embedding result no longer reads as the paper words it")
    proof.require(all(overlap[k]["scored"] == result["random"][k]["n"] for k in ("seed 1", "seed 2", "seed 3")) and overlap["mean_share"] > 0.8,
                  "the overlap count is not of the scored test events, or is no longer large")
    return (f"ranks the changed product in its top ten for {pct(rand['hits10'])} of held-out changes split at random; split by date "
            f"(signing plus 30 days, standing in for the day shown), {pct(shown['hits10'])}, below the {pct(shown['counting_hits10'])} from "
            f"counting each product's past changes. Counted afterwards: {100 * overlap['mean_share']:.0f}% of the random split's test changes "
            "share product and signing day with a training change. That split rewards recall; the arms also differ in other ways.")


def fill(paper, ttl):
    """Write into the paper the numbers that come from result files, so that none is typed by hand."""
    scores = json.loads((HERE/"bench/scores_v2.json").read_text())
    systems = ("owl", "sqlstrong", "valid", "static")
    num = lambda n: f"{n:,}"
    rows = ["| Kind of trouble | Questions | Ontology | SQL | Signed date | No dates |", "|---|---|---|---|---|---|"]
    for key, label in TROUBLE:
        rows.append("| " + " | ".join([label, num(scores["totals"]["by_category"][key])]
                                       + [num(scores[k]["by_category"].get(key, 0)) for k in systems]) + " |")
    rows.append("| All | " + " | ".join([num(scores["owl"]["of"])] + [num(scores[k]["right"]) for k in systems]) + " |")
    proof.require(sum(scores["totals"]["by_category"].values()) == scores["owl"]["of"] == 4360, "benchmark size")
    proof.require(scores["owl"]["right"] == scores["sqlstrong"]["right"] == 4360, "the paper states a 4,360 tie")
    proof.require((scores["owl"]["unknown_of"], scores["owl"]["reject_of"]) == (155, 528), "unknown and refusal counts")
    scale = json.loads((HERE/"scale/stats.json").read_text())["reasoner"]
    proof.require(scale["decisions"] == scale["owl_matches_listing_key"] == scale["owl_unlisted_matches"]
                  == scale["owl_approval_matches"] == scale["owl_slow_listing_matches"], "whole-feed agreement")
    graph = rdf.Graph().parse(data=ttl, format="turtle")
    first = (HERE/"bench/answers_owl_v2_first.csv").read_text()
    proof.require(first == (HERE/"bench/answers_owl_v2.csv").read_text() and first.count("\n") == 4361,
                  "the paper says this edition gives the same 4,360 answers as the first scored run")
    with (HERE/"fresh/results_v2.csv").open() as s:
        fresh = list(csv.DictReader(s))
    with (HERE/"fresh/expected.csv").open() as s:
        wanted = {(r["cutoff"], r["entry"]): r for r in csv.DictReader(s)}
    hits = sum(int(r["owl_dated_exact"]) == (wanted[(r["cutoff"], r["entry"])]["answer"] == "review") for r in fresh)
    proof.require((len(fresh), hits) == (52, 48), "the paper says 48 of 52 on the history we did not choose")
    selftest = json.loads((HERE/"final/selftest.json").read_text())
    proof.require(selftest["sha256"] == hashlib.sha256(ttl.encode()).hexdigest() and selftest["differ"] == 0
                  and selftest["cores"] == 4 and selftest["leak_moved"] == 0,
                  "run final_build.py --selftest: the carried tests were not timed on this file")
    ahead = json.loads((HERE/"scale/anticipation.json").read_text())["ingredient"]
    proof.require(ahead["lift"] < 1.1 and "59.8%" in (HERE/"scale/ANTICIPATION_CHECK.md").read_text(), "the anticipation result the paper states")
    values = {"NAME": NAME, "BENCH_TABLE": "\n".join(rows), "TRIPLES": num(len(graph)),
              "INDIVIDUALS": num(len(set(graph.subjects(rdf.RDF.type, rdf.OWL.NamedIndividual)))),
              "SELFTEST_MINUTES": selftest["minutes_words"], "LEAK_MINUTES": selftest["leak_minutes_words"],
              "LEAK_SAME": num(selftest["leak_same"]), "LEAK_LATER": num(selftest["leak_later_no"] + selftest["leak_later_unknown"]),
              "LEAK_LATER_WORDS": ("the whole file answers \"not yet\" to every one" if not selftest["leak_later_unknown"] else
                                   f"the whole file answers \"not yet\" to {num(selftest['leak_later_no'])} and unknown to "
                                   f"{num(selftest['leak_later_unknown'])}, never yes"),
              "ANT_FLAGS": num(ahead["scored_flags"]), "ANT_PRECISION": str(ahead["precision_pct"]), "ANT_BASE": str(ahead["base_rate_primary_pct"]),
              "EMBEDDING": embedding_words(),
              "SCALE_PRODUCTS": num(scale["products"]), "SCALE_DECISIONS": num(scale["decisions"]),
              "SCALE_SAME": num(scale["same_without_later_records"]), "SCALE_UNLISTED": num(scale["in_effect_unlisted_decisions"])}
    proof.require(scale["same_without_later_records"] == scale["decisions"], "the paper says no known answer moved")
    for key, value in values.items():
        paper = paper.replace("{{" + key + "}}", value)
    proof.require("{{" not in paper, "unfilled placeholder")
    return paper


def check_numbers(paper, ttl, rows, cut):
    """Counts the paper states about the supplied file are recounted from the file."""
    g = rdf.Graph().parse(data=ttl, format="turtle")
    N, T = asof.N, rdf.RDF.type
    own = lambda kind: {x for x in g.subjects(T, kind) if str(x).startswith(str(N))}
    invented = {x for x in g.subjects(N.dataKind, None) if "ynthetic" in str(g.value(x, N.dataKind))}
    people = set(g.subjects(T, rdf.OWL.NamedIndividual))
    fake = sum(r[0].startswith("c_") for r in rows)
    drugs = set(g.subjects(T, N.Drug))
    real_drugs = drugs - invented
    with_id = {d for d in real_drugs if (d, asof.INGREDIENT, None) in g}
    say = {f"{len(rows)} expected answers": True, f"{len(rows) - fake} on real records and {fake} on": True,
           f"Of the {len(rows)}, {sum(r[3] == 'unknown' for r in rows)} are unknown": True,
           f"compares: {len(rows)} of {len(rows)}": True,
           f"{cut[0] + cut[1]:,} known and in-effect answers": True, f"{cut[2]} real days": True,
           f"{len(own(rdf.OWL.Class))} classes, {len(own(rdf.OWL.ObjectProperty)) + len(own(rdf.OWL.DatatypeProperty))} properties and "
           f"{len(own(rdf.OWL.AnnotationProperty))} annotation properties of its own": True,
           f"{len(people)} individuals, {len(invented)} of them invented": True,
           f"Seventeen of {len(real_drugs)} real products": len(with_id) == 17}
    outside = ("bioregistry.io/rxnorm:", "obo/CHEBI_", "id.nlm.nih.gov/mesh/", "drugs.ncats.io/drug/", "obo/HP_", "bioregistry.io/clinicaltrials:")
    joins = sum(any(k in str(o) for k in outside) for s, p, o in g if isinstance(o, rdf.URIRef) and p != rdf.URIRef("http://purl.org/dc/terms/source"))
    say[f"In all, {joins} links go to"] = True
    review = [r for r in rows if not r[0].startswith("c_") and r[2] == "review"]
    undated = {str(e).split("#")[-1] for e in g.subjects(T, N.Entry)
               if any((None, N.revises, b) in g for b in g.objects(e, N.reliesOn))}
    say[f"On the {len(review)} review questions"] = True
    say[f"all {len(review)} expected answers"] = True
    say[f"The undated class gets {sum((r[0] in undated) != (r[3] == 'yes') for r in review)} wrong"] = True
    # the usual alert: any notice about the entry's drug, public since the entry was opened and by the day asked
    iso = {d: str(v) for d, v in g.subject_objects(N.isoDay)}
    notices = [(iso.get(g.value(n, N.publicOn)), set(g.objects(n, N.aboutDrug))) for n in g.subjects(T, N.Change)]
    def by_name(entry, day):
        opened, drug = iso[g.value(N[entry], N.entryOn)], set(g.objects(N[entry], N.aboutDrug))
        return any(when and opened <= when <= day and drug & about for when, about in notices)
    missed = sorted({r[0] for r in review if by_name(r[0], r[1]) != (r[3] == "yes")})
    say[f"the usual alert, gets {sum(by_name(r[0], r[1]) != (r[3] == 'yes') for r in review)} wrong"] = \
        missed == ["hrtEndometrial", "riskMention", "warning"]          # entries B, D and G, as the paper says
    real = [(n, b) for n, b in g.subject_objects(N.revises) if not str(n).split("#")[-1].startswith("c_")]
    say[f"{len(real)} links from {len({n for n, _ in real})} notices"] = True
    say[["", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve"][cut[3]]
        + " planted faults, one per rule"] = True
    # one announcement, many labels: recounted from FDA's labeling-change file, Enjuvia dated by its signed letter
    sys.path.insert(0, str(HERE/"scale"))
    import hormone_class
    products, changed = hormone_class.recount({"ENJUVIA": iso[g.value(N.feed1338letter, N.effectiveOn)]})
    say[f"{len(changed)} of {products} menopausal estrogen products"] = hormone_class.gaps(changed) == [94, 354]
    say["on two days, 94 and 354 days after it (Enjuvia by its letter)"] = hormone_class.gaps(changed) == [94, 354]
    for words, holds in say.items():
        proof.require(holds and words in paper, "the paper should say: " + words)
    print("counts stated in the paper agree with the file:", len(say))


def audit_sources(paper, ttl):
    """References are numbered 1..REFERENCES and all cited; every source the ontology names is linked in the paper."""
    body, refs = paper.split("## References")
    ids = [int(n) for n in re.findall(r"^(\d+)\. ", refs, re.M)]
    cited = set()
    for entry in re.findall(r"\[([\d ,–-]+)\]", body):
        for item in entry.split(","):
            a, *b = re.split("–|-", item.strip())
            cited.update(range(int(a), int(b[0] if b else a) + 1))
    proof.require(ids == list(range(1, REFERENCES+1)) and cited == set(ids), "citation numbering")
    graph = rdf.Graph().parse(data=ttl, format="turtle")
    sources = {str(o) for o in graph.objects(None, rdf.URIRef("http://purl.org/dc/terms/source"))}
    linked = re.findall(r"\]\((https?://[^)]+)\)", refs)
    missing = sorted(sources - set(linked))
    proof.require(sources and not missing, "ontology source missing from paper: " + " ".join(missing))
    proof.require(len(ttl.encode()) <= 3_000_000, "ontology size")
    print(len(ids), "references,", len(linked), "links,", len(sources), "sources named in the ontology,", len(ttl.encode()), "Turtle bytes")
    return linked


def keyed(g):
    """(individual, day, ask, answer) for every expected answer written in the file."""
    for s, o in sorted(g.subject_objects(asof.N.keyed)):
        day, ask, answer = str(o).split()
        yield str(s).split("#")[-1], day, ask, answer


def check_keyed(ttl):
    """Every expected answer the file carries is re-derived under HermiT."""
    g = rdf.Graph().parse(data=ttl, format="turtle")
    rows = list(keyed(g))
    proof.require(len(rows) >= 100, "too few expected answers in the file")
    by_day = {}
    for row in rows:
        by_day.setdefault(row[1], []).append(row)
    wrong = []
    for day, wanted in sorted(by_day.items()):
        m = asof.ask(g, day)
        for x, _, ask, expected in wanted:
            got = asof.answer(m, x, ask)
            if got != expected:
                wrong.append(f"{x} on {day}: {ask} expected {expected}, reasoner says {got}")
    proof.require(not wrong, "\n".join(wrong))
    counts = {a: sum(r[3] == a for r in rows) for a in ("yes", "no", "unknown")}
    print(len(rows), "expected answers in the file re-derived under HermiT on", len(by_day), "days:", counts)
    return rows


HISTORY = {  # ten dates of the three real histories: entries with a review triggered by that day
    "2011-05-18": set(), "2013-11-24": set(), "2013-11-25": {"access", "useLimit"}, "2014-05-07": {"access", "useLimit"},
    "2020-08-18": {"access", "useLimit"}, "2020-08-25": {"access", "useLimit"},
    "2020-08-26": {"access", "useLimit", "boxPlacement", "riskSize"},
    "2025-11-09": {"access", "useLimit", "boxPlacement", "riskSize"},
    "2025-11-10": {"access", "useLimit", "boxPlacement", "riskSize", "hrtBox"},
    "2026-11-03": {"access", "useLimit", "boxPlacement", "riskSize", "hrtBox"}}
ENTRIES = {"access", "useLimit", "warning", "warning14", "boxPlacement", "riskMention", "riskSize", "hrtBox", "hrtEndometrial"}
SIGNED = [("label2007aug", "2007-08-14"), ("label2007", "2007-11-14"), ("label2011feb", "2011-02-03"), ("initial", "2011-05-18"), ("mod2011", "2011-11-13"), ("mod2012", "2012-05-30"),
          ("shared2013", "2013-01-25"), ("modified2013", "2013-09-16"), ("modified", "2014-05-07"), ("ended", "2015-12-16"), ("originalBox", "2017-07-25"),
          ("removeBox", "2020-08-18"), ("vdLabel2024", "2024-02-15"), ("feed1338letter", "2026-02-12"), ("feed1352", "2026-10-30")]


def check_history(ttl):
    """Ten dates under HermiT, with and without literals: reviews triggered, proven non-triggers, approvals in
    effect, and what a graph with no dates would say. Then: two selected days are rejected."""
    g = rdf.Graph().parse(data=ttl, format="turtle")
    for iso, expected in sorted(HISTORY.items()):
        for hide in (False, True):
            m = asof.ask(g, iso, hide_text=hide)
            proof.require(m["ReviewByCutoff"] & ENTRIES == expected and m["NoTriggerByCutoff"] & ENTRIES == ENTRIES - expected
                          and {s for s, _ in SIGNED} & m["EffectiveByCutoff"] == {s for s, day in SIGNED if day <= iso}
                          and m["ReviewCandidate"] & ENTRIES == {"access", "useLimit", "boxPlacement", "riskSize", "hrtBox"},
                          f"disagreement on {iso}")
    twice = asof.select(g, "2013-11-25")
    twice.add((asof.days(g)["2020-08-26"], rdf.RDF.type, asof.N.Cutoff))
    try:
        asof.classify(twice, ["ReviewByCutoff"])
    except asof.Inconsistent:
        print("ten dates give the expected sets under HermiT, with and without literals; two selected days are rejected")
    else:
        raise ValueError("two selected days accepted")


IN_EFFECT = ("holds", "stale", "ahead", "silent")   # answers about what was in force, from records signed by the day


KNOWN_PLAN = (("Entry", ("review", "supported", "outdated", "quiet", "waiting")), ("Change", ("standing",)),
              ("Approval", ("standing",)), ("State", ("shown",)), ("Drug", ("ingredient",)))
EFFECT_PLAN = (("State", ("holds",)), ("Entry", ("stale", "ahead", "silent")))


def check_cut(rows):
    """The future removed, twice, on every real day that carries an expected answer.
    1. Known view: take away every record a reader could not have had by the day (public, shown, signed or opened
       later). A state stays if its beginning had been shown, and is left open if its end had not. No 'known'
       answer may move.
    2. In-effect view: take away every record dated after the day and keep approvals signed by the day, shown or
       not; a state that ends later is left open. No 'in effect' answer about a state or an entry may move.
    The script the file carries (:leakTest) makes the same comparison in its own process; --selftest times it.
    Then one planted fault for each guard."""
    g = rdf.Graph().parse(data=bare(), format="turtle")
    full = rdf.Graph().parse(data=ontology(), format="turtle")
    days = sorted({day for _, day, _, _ in rows if day < "2100"})
    local = lambda graph, kind: {str(s).split("#")[-1] for s in graph.subjects(rdf.RDF.type, asof.N[kind])}
    count = {asof.cut: 0, asof.cut_signed: 0}
    later = {"yes": 0, "no": 0, "unknown": 0}       # answers about records a reader on the day could not have named
    removed = 0
    for day in days:
        a = asof.ask(full, day)
        for reduce, plan in ((asof.cut, KNOWN_PLAN), (asof.cut_signed, EFFECT_PLAN)):
            smaller, gone = reduce(g, day)
            b = asof.ask(smaller, day)
            for kind, asks in plan:
                for x in sorted(local(smaller, kind)):
                    for ask in asks:
                        proof.require(asof.answer(a, x, ask) == asof.answer(b, x, ask),
                                      f"{x} on {day}: {ask} changes when later records are removed")
                        count[reduce] += 1
                for x in sorted(local(full, kind) - local(smaller, kind)):
                    for ask in asks:
                        later[asof.answer(a, x, ask)] += 1
            removed = max(removed, len(gone))
    known, effect = count[asof.cut], count[asof.cut_signed]
    carried = json.loads((HERE/"final/selftest.json").read_text())
    proof.require(later["yes"] == 0, "the whole file says yes about a record that did not yet exist on the day")
    proof.require((carried["leak_same"], carried["leak_moved"], carried["leak_days"], carried["leak_later_no"],
                   carried["leak_later_unknown"]) == (known + effect, 0, len(days), later["no"], later["unknown"]),
                  "the test the file carries and the build's own test disagree: run --selftest")
    print(f"the future removed on {len(days)} real days: {known} 'known' answers and {effect} 'in effect' answers are "
          f"unchanged (up to {removed} individuals removed); the script the file carries counts the same {known + effect}")
    return known, effect, len(days), controls(full)


def controls(full):
    """One planted fault for each guard added in editions 2.1.0 and 2.2.0. Each is planted in the records, the closing
    statements are rewritten, and the file must then be inconsistent with no day selected. Rewriting the closing
    statements first means only the guard under test can be the cause."""
    N, T = asof.N, rdf.RDF.type
    base = rdf.Graph().parse(data=bare(), format="turtle")
    day = asof.days(base)
    def refused(change):
        g = rdf.Graph()
        for t in base:
            g.add(t)
        change(g)
        for t in asof.closures(g):
            g.add(t)
        try:
            asof.classify(g, ["Entry"])
        except asof.Inconsistent:
            return True
        return False
    def moved(g):                                   # an approval's date moved; the state it ended left where it was
        g.remove((N.modified, N.effectiveOn, day["2014-05-07"])); g.add((N.modified, N.effectiveOn, day["2014-05-08"]))
    def looped(g):                                  # the calendar runs in a circle
        g.add((day["2020-08-26"], asof.TIME.before, day["2013-11-25"]))
    def twoway(g):                                  # two records each said to correct the other
        g.add((N.feed1338, N.corrects, N.feed1338letter))
    def crossed(g):                                 # a notice said to correct an approval
        g.add((N.invBulletin, N.corrects, N.removeBox))
    def early(g):                                   # an approval shown before it was signed
        g.remove((N.removeBox, N.recordedOn, day["2020-08-19"])); g.add((N.removeBox, N.recordedOn, day["2020-08-17"]))
    def hasty(g):                                   # a correction shown before the record it corrects
        for t in ((N.hastyNotice, T, rdf.OWL.NamedIndividual), (N.hastyNotice, T, N.Change), (N.hastyNotice, N.corrects, N.invBulletin),
                  (N.hastyNotice, N.publicOn, day["2020-08-25"]), (N.hastyNotice, N.recordedOn, day["2020-08-25"])):
            g.add(t)
    def unseen(g):                                  # a notice shown before it is public
        g.remove((N.invBulletin, N.recordedOn, day["2020-08-26"])); g.add((N.invBulletin, N.recordedOn, day["2020-08-25"]))
    def backward(g):                                # a notice public before the finding it revises
        for t in ((N.backNotice, T, rdf.OWL.NamedIndividual), (N.backNotice, T, N.Change), (N.backNotice, N.revises, N.accessBasis),
                  (N.backNotice, N.publicOn, day["2011-05-18"]), (N.backNotice, N.recordedOn, day["2011-05-18"])):
            g.add(t)
    def unshown(g):                                 # a finding read from a letter, made public before the letter was shown
        g.remove((N.accessBasis, N.publicOn, day["2011-05-24"])); g.add((N.accessBasis, N.publicOn, day["2011-05-18"]))
    def corrected(g):                               # a state said to begin with a record that a letter has corrected
        for t in ((N.plantedState, T, rdf.OWL.NamedIndividual), (N.plantedState, T, N.State), (N.plantedState, N.beganWith, N.feed1338)):
            g.add(t)
    def otherdrug(g):                               # an entry resting on a finding about another drug
        g.add((N.boxPlacement, N.reliesOn, N.boxBasis))
    def otherdrug2(g):                              # a notice revising a finding about another drug
        g.add((N.invBulletin, N.revises, N.boxBasis))
    proof.require(not refused(lambda g: None), "the records as supplied should be consistent")
    faults = ((moved, "approval date moved away from the state it ended"), (looped, "calendar loop"),
              (twoway, "two records correct each other"), (crossed, "a notice corrects an approval"),
              (early, "approval shown before it was signed"), (hasty, "correction shown before its original"),
              (unseen, "notice shown before it is public"), (backward, "notice public before the finding it revises"),
              (unshown, "finding public before the letter that states it was shown"),
              (corrected, "state begins with a corrected record"), (otherdrug, "entry rests on a finding about another drug"),
              (otherdrug2, "notice revises a finding about another drug"))
    for change, why in faults:
        proof.require(refused(change), "accepted: " + why)
    print(len(faults), "planted faults each make the file inconsistent with no day selected")
    late_correction()
    return len(faults)


def late_correction():
    """A correction that arrives on the last real day must not change any 'known' class on an earlier day.
    One planted correction of an approval and one of a notice; every class marked 'known' is compared."""
    N, T = asof.N, rdf.RDF.type
    base = rdf.Graph().parse(data=bare(), format="turtle")
    day = asof.days(base)
    last = max(k for k in day if k < "2100")
    planted = rdf.Graph()
    for t in base:
        planted.add(t)
    for new, kind, old in ((N.lateLetter, N.Approval, N.feed1345), (N.lateNotice, N.Change, N.invBulletin)):
        for t in ((new, T, rdf.OWL.NamedIndividual), (new, T, kind), (new, N.corrects, old), (new, N.recordedOn, day[last])):
            planted.add(t)
        planted.add((new, N.effectiveOn if kind == N.Approval else N.publicOn, day[last]))
    for g in (base, planted):
        for t in asof.closures(g):
            g.add(t)
    known = sorted(str(c).split("#")[-1] for c in base.subjects(N.view, rdf.Literal("known")))
    proof.require("ListedByCutoff" in known and "StandingRecord" in known and len(known) >= 12, "classes marked known")
    compared = 0
    for iso in ("2020-08-26", "2026-02-12", "2026-11-03"):
        a, b = asof.ask(base, iso, known), asof.ask(planted, iso, known)
        for c in known:
            proof.require(a[c] == b[c] - {"lateLetter", "lateNotice"}, f"{c} on {iso} moves when a later correction is added")
            compared += len(a[c])
    after = asof.ask(planted, last, ["SupersededRecord"])["SupersededRecord"]
    proof.require({"feed1345", "invBulletin"} <= after, "the planted corrections count from the day they arrive")
    print(f"a correction planted on {last} moves none of the {len(known)} classes marked 'known' on three earlier days "
          f"({compared} memberships compared), and counts from {last}")


def grid(block):
    rows = [[v.strip() for v in s.strip("|").split("|")] for s in block.splitlines()]
    del rows[1]
    lead = 14 if len(rows) > 10 else 15
    cells = [[proof.para(v, 12.3, lead, i == 0, "#FFFFFF" if i == 0 else proof.INK)
              for v in row] for i, row in enumerate(rows)]
    pad = 2 if len(rows) > 10 else 4
    return Table(cells, colWidths=WIDTHS[rows[0][0]], style=TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(proof.SEA)),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.HexColor(proof.PALE), colors.HexColor("#F6F9FA")]),
        ("TOPPADDING", (0, 0), (-1, -1), pad), ("BOTTOMPADDING", (0, 0), (-1, -1), pad)]))


class OrderFigure(Flowable):
    """Page 1 figure: one change, three days, in two orders."""
    X = (112, 290, 462)
    ROWS = [("Avandia", "program eased", [("Nov 25, 2013", "said"), ("May 7, 2014", "signed"), ("May 12, 2014", "shown")], ["163 days", "5 days"]),
            ("Invokana", "box removed", [("Aug 18, 2020", "signed"), ("Aug 25, 2020", "shown"), ("Aug 26, 2020", "said")], ["7 days", "1 day"]),
            ("Vivelle-Dot", "box narrowed", [("Nov 10, 2025", "said"), ("Oct 30, 2026", "signed"), ("Nov 5, 2026", "shown")], ["354 days", "6 days"])]
    RECORDS = (("notice", "modified", "modifiedDailyMed"), ("invBulletin", "removeBox", "removeBoxDailyMed"),
               ("hrtAnnouncement", "feed1352", "vd2026dailyMed"))     # announced, signed, published on DailyMed
    HIGH = 124

    def wrap(self, width, height):
        self.width = width
        return width, self.HIGH

    def mark(self, x, y, kind):
        c = self.canv
        c.setStrokeColor(colors.HexColor(proof.SEA))
        c.setLineWidth(1.6)
        if kind == "signed":
            c.setFillColor(colors.HexColor(proof.SEA))
            c.rect(x-5, y-5, 10, 10, fill=1)
        elif kind == "said":
            c.setFillColor(colors.white)
            c.circle(x, y, 5.5, fill=1)
        else:
            c.setFillColor(colors.HexColor(proof.INK))
            path = c.beginPath()
            path.moveTo(x, y+7); path.lineTo(x+7, y); path.lineTo(x, y-7); path.lineTo(x-7, y); path.close()
            c.drawPath(path, fill=1, stroke=0)

    def draw(self):
        c = self.canv
        ink, sea = colors.HexColor(proof.INK), colors.HexColor(proof.SEA)
        c.setFillColor(colors.HexColor(proof.PALE))
        c.rect(0, 0, self.width, self.HIGH, fill=1, stroke=0)
        for i, (name, source, events, gaps) in enumerate(self.ROWS):
            y = 98 - 31*i
            for a, b, gap in zip(self.X, self.X[1:], gaps):
                c.setStrokeColor(sea)
                c.setLineWidth(1.2)
                c.line(a+7, y, b-9, y)
                c.line(b-9, y, b-17, y+4)
                c.line(b-9, y, b-17, y-4)
                c.setFillColor(sea)
                c.setFont("Helvetica-Bold", 11.5)
                c.drawCentredString((a+b)/2 + 14, y+8, gap)
            for x, (date, kind) in zip(self.X, events):
                self.mark(x, y, kind)
                c.setFillColor(ink)
                c.setFont("Helvetica-Bold", 11.5)
                c.drawString(x-6, y+8, date) if x == self.X[0] else c.drawCentredString(x, y+8, date)
            c.setFillColor(ink)
            c.setFont("Helvetica-Bold", 12.75)
            c.drawString(10, y+8, name)             # on the baseline of the dates: six lines to the inch at most
            c.setFont("Helvetica", 11)
            c.drawString(10, y-6, source)           # what the change was
        c.setFont("Helvetica", 12.5)
        for x, kind, words in ((112, "said", "announced"), (212, "signed", "in effect (signed)"), (352, "shown", "label on DailyMed")):
            self.mark(x, 13, kind)
            c.setFillColor(ink)
            c.drawString(x+12, 9, words)


class ModelFigure(Flowable):
    """Page 3 figure: the links an answer follows, and the day each thing carries."""
    BOXES = [("Entry", "day opened"), ("Finding", "day public"), ("Notice", "days public, shown"), ("Approval", "days signed, shown")]
    LINKS = ["relies on", "revises", "implements"]
    HIGH = 136

    def wrap(self, width, height):
        self.width = width
        return width, self.HIGH

    def draw(self):
        c = self.canv
        ink, sea = colors.HexColor(proof.INK), colors.HexColor(proof.SEA)
        c.setFillColor(colors.HexColor(proof.PALE))
        c.rect(0, 0, self.width, self.HIGH, fill=1, stroke=0)
        wide, step, left = 72, 144, 8
        xs = [left + step*i for i in range(4)]

        def box(x, y, words):
            c.setFillColor(colors.white); c.setStrokeColor(sea); c.setLineWidth(1.4)
            c.roundRect(x, y, wide, 26, 4, fill=1)
            c.setFillColor(ink); c.setFont("Helvetica-Bold", 12)
            c.drawCentredString(x + wide/2, y+9, words)

        def arrow(a, b, y):
            c.setStrokeColor(sea); c.setLineWidth(1.2)
            c.line(a, y, b, y)
            d = 7 if b > a else -7
            c.line(b, y, b-d, y+4); c.line(b, y, b-d, y-4)

        for x, (name, days) in zip(xs, self.BOXES):
            box(x, 82, name)
            c.setFont("Helvetica", 11.5); c.setFillColor(ink)
            c.drawCentredString(min(x + wide/2, self.width-54), 116, days)
        for i, words in enumerate(self.LINKS):
            a, b = xs[i] + wide, xs[i+1]
            arrow(a+3, b-3, 88) if i == 0 else arrow(b-3, a+3, 88)
            c.setFillColor(sea); c.setFont("Helvetica-Bold", 11.5)
            c.drawCentredString((a+b)/2, 93, words)
        box(xs[0], 30, "State")
        c.setStrokeColor(sea); c.setLineWidth(1.2)
        c.line(xs[0] + 24, 82, xs[0] + 24, 59); c.line(xs[0]+24, 57, xs[0]+20, 64); c.line(xs[0]+24, 57, xs[0]+28, 64)
        top = xs[3] + wide/2
        c.line(top, 82, top, 37)
        arrow(top, xs[0] + wide + 3, 37)
        c.setFillColor(sea); c.setFont("Helvetica-Bold", 11.5)
        c.drawString(xs[0] + 30, 65, "describes")
        c.drawCentredString((xs[0] + wide + top)/2, 42, "begins or ends")
        c.setFillColor(ink); c.setFont("Helvetica", 12)
        c.drawString(left, 9, "A state is an interval: it holds until a signed approval ends it.")


def render(text):
    buf = BytesIO()
    c = Canvas(buf, pagesize=(612, 792), invariant=1)
    c.setTitle(PDF_TITLE)
    c.setAuthor(AUTHOR)
    c.setSubject("Entry for the NIH It's About Time Challenge, Phase 1")
    c.setCreator("final_build.py")
    starts = [text.index(marker.replace("{{NAME}}", NAME)) for marker in STARTS] + [len(text)]
    proof.require(starts == sorted(starts) and starts[0] == 0, "section order")
    sea = colors.HexColor(proof.SEA)
    for n, (a, b) in enumerate(zip(starts, starts[1:]), 1):
        c.setFillColor(sea)
        c.setFont("Helvetica-Bold", 11.5)
        c.drawString(proof.LEFT, 749, NAME.upper() + "    /    " + TITLES[n-1].upper())
        c.drawRightString(566, 749, f"{n:02d}    /    10")
        c.setStrokeColor(sea)
        c.line(proof.LEFT, 738, 566, 738)
        c.setFont("Helvetica", 12)
        c.drawString(proof.LEFT, 32, (AUTHOR + "     /     " if n == 1 else "") + FOOT_LEFT)
        c.drawRightString(566, 32, FOOT_RIGHT)
        blocks = text[a:b].strip().split("\n\n")
        if n == 10:
            blocks = [blocks[0]] + blocks[1].splitlines() + blocks[2:]
        y = 722
        for block in blocks:
            if block.startswith("<!--"):
                continue
            if block.startswith("```sparql\n"):
                proof.require(block.endswith("\n```"), "incomplete query")
                ob = Preformatted(block[10:-4], ParagraphStyle(
                    "query", fontName="Courier", fontSize=11.5, leading=15, textColor=sea))
            elif block.startswith("#"):
                title = block.lstrip("# ").split(" | ")[-1]
                size = 24 if n == 1 else 16 if y == 722 else 14
                ob = proof.para(title, size, size+4, True, proof.SEA if y < 722 else proof.INK)
            elif block.startswith("|"):
                ob = grid(block)
            elif block == "[[figure: order of events]]":
                ob = OrderFigure()
            elif block == "[[figure: model]]":
                ob = ModelFigure()
            elif n == 1:
                ob = proof.para(block, 13, 18)
            else:
                ob = proof.para(block, *((12, 14) if n == 10 else (12.3, 14) if n == 2 else (12.3, 14.5)))
            _, height = ob.wrap(proof.WIDTH, 720)
            y -= height
            ob.drawOn(c, proof.LEFT, y)
            y -= 7 if n == 2 else 4 if n == 10 else 11
        print(n, "bottom", round(y))
        proof.require(y >= 43, f"page {n} overflow")
        c.showPage()
    c.save()
    return buf.getvalue()


def check_fonts(pdf):
    """Every typeface used must be inside the PDF."""
    with fitz.open(stream=pdf, filetype="pdf") as doc:
        fonts = {(f[3], f[1]) for page in doc for f in page.get_fonts()}
    proof.require(all(kind == "ttf" for _, kind in fonts), "a typeface is not embedded")
    print("typefaces embedded:", ", ".join(sorted(name.split("+")[-1] for name, _ in fonts)))


def check_queries(paper, pdf, ttl):
    """The printed queries must appear intact in the PDF and give the stated answers in three serialisations."""
    queries = re.findall(r"```sparql\n(.*?)\n```", paper, re.S)
    proof.require(len(queries) == 1, "expected one printed query")
    norm = lambda q: " ".join(q.split())
    with fitz.open(stream=pdf, filetype="pdf") as doc:
        printed = norm(" ".join(page.get_text() for page in doc))
        proof.require(not any("Private" in page.get_text() for page in doc), "private marking left in")
    for q in queries:
        proof.require(norm(q) in printed, "printed query differs from source")
    trigger, = queries
    figure_days(ttl)
    for fmt in ("turtle", "xml", "nt"):
        g = rdf.Graph().parse(data=rdf.Graph().parse(data=ttl, format="turtle").serialize(format=fmt), format=fmt)
        local = lambda rows: {tuple(str(v).split("#")[-1] for v in row) for row in rows}
        ask = lambda day: local(g.query(trigger.replace('"2013-11-25"', f'"{day}"')))
        proof.require(trigger.count('"2013-11-25"') == 1, "trigger date")
        proof.require(ask("2013-11-24") == set(), "Nov 24 should be empty")
        avandia = {("access", "notice"), ("useLimit", "notice")}
        proof.require(ask("2013-11-25") == avandia, "Nov 25 pairs")
        proof.require(ask("2020-08-25") == avandia, "Aug 25 pairs")
        proof.require(ask("2020-08-26") == avandia | {("boxPlacement", "invBulletin"), ("riskSize", "invBulletin")}, "Aug 26 pairs")
        print(fmt, "the printed query gives the stated answers")


def figure_days(ttl):
    """The page-1 figure's nine days and six gaps are the days of the records in the file."""
    g = rdf.Graph().parse(data=ttl, format="turtle")
    N = asof.N
    day = lambda x, p: dt.date.fromisoformat(str(g.value(g.value(N[x], N[p]), N.isoDay)))
    show = lambda d: d.strftime("%b ") + str(d.day) + d.strftime(", %Y")
    for (name, _, events, gaps), (notice, approval, dailymed) in zip(OrderFigure.ROWS, OrderFigure.RECORDS):
        proof.require((N[dailymed], N.sameActAs, N[approval]) in g, "the DailyMed record is of the same act: " + name)
        days = {"said": day(notice, "publicOn"), "signed": day(approval, "effectiveOn"), "shown": day(dailymed, "recordedOn")}
        proof.require([(show(days[k]), k) for _, k in events] == events, "figure days differ from the file: " + name)
        order = [days[k] for _, k in events]
        proof.require([f"{(b - a).days} day" + "s" * ((b - a).days != 1) for a, b in zip(order, order[1:])] == gaps, "figure gaps: " + name)
    print("the page-1 figure's days and gaps are those of the records in the file")


def build(paper_too=True):
    ttl = ontology()
    out = {NAME + ".ttl": ttl.encode()}
    if paper_too:
        paper = fill((HERE/"final/paper.md").read_text(encoding="utf8"), ttl)
        urls = audit_sources(paper, ttl)
        pdf = render(paper)
        proof.inspect(pdf, urls)
        if FONTS_INSIDE:
            check_fonts(pdf)
        check_queries(paper, pdf, ttl)
        out[NAME + ".pdf"] = pdf
    check_history(ttl)
    check_rebuild(ttl)
    rows = check_keyed(ttl)
    cut = check_cut(rows)
    if paper_too:
        check_numbers(paper, ttl, rows, cut)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--ontology", action="store_true")
    parser.add_argument("--selftest", action="store_true", help="time the test the file carries, on the file as built")
    args = parser.parse_args()
    if args.selftest:
        time_selftest()
        raise SystemExit
    for name, data in build(not args.ontology).items():
        path = args.destination/name
        if args.verify:
            proof.require(path.read_bytes() == data, f"mismatch: {name}")
        else:
            path.write_bytes(data)
        print(name, len(data))
