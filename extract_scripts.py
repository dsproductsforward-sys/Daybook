"""Write out the three Python scripts the ontology file carries, so they can be run on that file alone.

    python extract_scripts.py final/Daybook.ttl out/
    python out/selfcheck.py final/Daybook.ttl          re-derives every expected answer in the file
    python out/leaktest.py final/Daybook.ttl           removes the future on every real keyed day and compares
    python out/rebuild.py final/Daybook.ttl new.ttl    rewrites the closing statements after a record is added

Each script is the value of an annotation on the ontology itself. Needs rdflib; the scripts need owlready2 and Java.
"""
import sys
from pathlib import Path

import rdflib

NAMES = {"selfCheck": "selfcheck.py", "leakTest": "leaktest.py", "buildScript": "rebuild.py"}

if __name__ == "__main__":
    source, target = Path(sys.argv[1]), Path(sys.argv[2])
    target.mkdir(parents=True, exist_ok=True)
    graph = rdflib.Graph().parse(source, format="turtle")
    for prop, text in sorted((str(p).split("#")[-1], str(o)) for _, p, o in graph if str(p).split("#")[-1] in NAMES):
        (target/NAMES[prop]).write_text(text, encoding="utf8")
        print("wrote", target/NAMES[prop], len(text.splitlines()), "lines")
