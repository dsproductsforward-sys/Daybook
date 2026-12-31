def rebuild(source, target):
    g = rdf.Graph().parse(source, format="turtle")
    kinds = ("Day", "Drug", "Trial", "Finding", "Entry", "Change", "Approval", "State", "Span", "StatusLine")
    bare = sorted({name(s) for k in kinds for s in g.subjects(RDF.type, N[k]) if (s, RDF.type, OWL.NamedIndividual) not in g})
    if bare:
        sys.exit("Each record must also be declared as owl:NamedIndividual. Missing on: " + " ".join(bare))
    strip(g)
    check_records(g)
    chain = order(g)
    check_order(g)
    written = rdf.Graph().parse(data=HEAD + closure_text(g) + integrity_text(g) + listing_text(g), format="turtle")
    for t in written:
        g.add(t)
    g.add((ONTOLOGY, N.sealed, rdf.Literal(seal(g))))
    g.serialize(target, format="turtle")
    print(len(chain), "days put in order;", len(written), "triples of closing and integrity statements written;",
          len(g), "triples in", target)


if __name__ == "__main__":
    rebuild(sys.argv[1], sys.argv[2])
