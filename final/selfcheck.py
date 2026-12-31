# Re-derives every expected answer this ontology file carries. Nothing else is needed: the file is its own test.
# Needs Python 3, Java, and:  pip install rdflib owlready2      Run:  python selfcheck.py FILE.ttl
# For each day named in a :keyed annotation it marks that day as the selected day, runs HermiT, and compares.
# It takes the days one after another: about a quarter of an hour. Written and tested with Python 3.13, rdflib 7.6.0,
# owlready2 0.51 (which brings HermiT) and Java 21.
import sys, tempfile
import rdflib, owlready2
import rdflib as rdf
NS = "urn:uuid:a30f19d8-01d1-4c3f-8472-50c89c549a76#"
N = rdf.Namespace(NS)


# {{SEAL}}

ASKS = {"review": ("ReviewByCutoff", ["NoTriggerByCutoff"]), "supported": ("StillSupported", ["NotSupported"]),
        "holds": ("HoldsAtCutoff", ["ExpiredByCutoff", "NotYetBegun"]), "stale": ("DescribesEndedState", ["DescribesLiveState"]),
        "ahead": ("AnnouncedAhead", ["NotAnnouncedAhead"]), "silent": ("ChangedUnannounced", ["NotChangedUnannounced"]),
        "unlisted": ("EffectiveUnrecorded", ["NotYetEffective", "ListedByCutoff"]),
        "standing": ("StandingRecord", ["SupersededRecord", "NotYetRecorded"]),
        "shown": ("ShownInForce", ["ShownEnded", "ShownNotBegun"]), "outdated": ("DescribesShownEnded", ["DescribesShownLive"]),
        "quiet": ("ShownUnannounced", ["NotShownUnannounced"]),
        "ingredient": ("SameIngredientRevised", ["NoSameIngredientRevised"]),
        "waiting": ("WaitingByCutoff", ["SettledByCutoff"])}
g = rdflib.Graph().parse(sys.argv[1], format="turtle")
if str(g.value(rdflib.URIRef(NS[:-1]), N.sealed)) != seal(g):
    sys.exit("This file's records were changed after its last build. Run the builder it carries (rebuild.py), "
             "then run this check on the file that writes.")
marker = {str(o): s for s, o in g.subject_objects(rdflib.URIRef(NS + "isoDay"))}
wanted = {}
for s, o in g.subject_objects(rdflib.URIRef(NS + "keyed")):
    day, ask, answer = str(o).split()
    wanted.setdefault(day, []).append((str(s).split("#")[1], ask, answer))
right = wrong = 0
for day in sorted(wanted):
    copy = rdflib.Graph()
    for t in g:
        copy.add(t)
    copy.add((marker[day], rdflib.RDF.type, rdflib.URIRef(NS + "Cutoff")))
    with tempfile.TemporaryDirectory() as folder:
        copy.serialize(folder + "/day.owl", format="xml")
        world = owlready2.World()
        onto = world.get_ontology("file://" + folder + "/day.owl").load()
        with onto:
            owlready2.sync_reasoner_hermit(world, infer_property_values=False, debug=0)
    for x, ask, answer in wanted[day]:
        kinds = {getattr(c, "name", "") for c in world[NS + x].INDIRECT_is_a}
        yes, no = ASKS[ask]
        got = "yes" if yes in kinds else "no" if kinds & set(no) else "unknown"
        right, wrong = right + (got == answer), wrong + (got != answer)
        if got != answer:
            print("DIFFERS:", x, day, ask, "expected", answer, "got", got)
print(right, "expected answers re-derived,", wrong, "differ, on", len(wanted), "days")
