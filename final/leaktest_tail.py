def answers(g, iso):
    """Every individual's inferred classes with one day selected, under HermiT."""
    copy = select(g, iso)
    with tempfile.TemporaryDirectory() as folder:
        copy.serialize(folder + "/day.owl", format="xml")
        world = owlready2.World()
        onto = world.get_ontology("file://" + folder + "/day.owl").load()
        with onto:
            owlready2.sync_reasoner_hermit(world, infer_property_values=False, debug=0)
        kinds = {}
        for s in set(copy.subjects(RDF.type, OWL.NamedIndividual)):
            x = world[str(s)]
            kinds[str(s).split("#")[-1]] = {getattr(c, "name", "") for c in x.INDIRECT_is_a} if x is not None else set()
    return kinds


def said(kinds, x, ask):
    yes, no = ASKS[ask]
    return "yes" if yes in kinds[x] else "no" if kinds[x] & set(no) else "unknown"


def main(path):
    whole = rdf.Graph().parse(path, format="turtle")
    if str(whole.value(rdf.URIRef(NS[:-1]), N.sealed)) != seal(whole):
        sys.exit("This file's records were changed after its last build. Run the builder it carries (rebuild.py) first.")
    bare = rdf.Graph().parse(path, format="turtle")
    strip(bare)                       # the records alone: every statement a build wrote is taken out
    order(bare)
    real = sorted({str(o).split()[0] for o in whole.objects(None, N.keyed) if str(o) < "2100"})
    local = lambda g, kind: sorted(str(s).split("#")[-1] for s in set(g.subjects(RDF.type, N[kind])))
    same = differ = 0
    later = {"yes": 0, "no": 0, "unknown": 0}      # answers about records a reader on the day could not have named
    for iso in real:
        full = answers(whole, iso)
        for reduce, plan in ((cut, (("Entry", ("review", "supported", "outdated", "quiet", "waiting")), ("Change", ("standing",)),
                                    ("Approval", ("standing",)), ("State", ("shown",)), ("Drug", ("ingredient",)))),
                             (cut_signed, (("State", ("holds",)), ("Entry", ("stale", "ahead", "silent"))))):
            smaller, gone = reduce(bare, iso)
            part = answers(smaller, iso)
            for kind, asks in plan:
                for x in local(smaller, kind):
                    for ask in asks:
                        a, b = said(full, x, ask), said(part, x, ask)
                        same, differ = same + (a == b), differ + (a != b)
                        if a != b:
                            print("MOVES:", x, iso, ask, "whole file", a, "future removed", b)
                for x in sorted(set(local(whole, kind)) - set(local(smaller, kind))):
                    for ask in asks:
                        later[said(full, x, ask)] += 1
                        if said(full, x, ask) == "yes":
                            print("LEAK:", x, iso, ask, "is yes in the whole file for a record that did not yet exist")
    print(later["no"], "answers about records that did not yet exist for a reader on the day are 'not yet' (no),",
          later["unknown"], "unknown,", later["yes"], "yes")
    print(same, "answers unchanged,", differ, "moved, with the future removed on", len(real), "days")


if __name__ == "__main__":
    main(sys.argv[1])
