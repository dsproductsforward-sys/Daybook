"""Reasoner harness for edition 2: order check, one selected day, HermiT classes, the closure and integrity
statements the build writes, and the cut that removes every record a reader could not have had on a day.
Three-valued answers come from pairs of classes: proven yes, proven no, or neither.
(The harness for edition 1.0.0 is kept in frozen/v1.0.0/.)"""
import tempfile
from datetime import date
from pathlib import Path

import jpype
import owlready2
import rdflib as rdf
from rdflib.collection import Collection
from rdflib.namespace import OWL, RDF

N = rdf.Namespace("urn:uuid:a30f19d8-01d1-4c3f-8472-50c89c549a76#")
TIME = rdf.Namespace("http://www.w3.org/2006/time#")
# question -> (proven-yes class, proven-no classes). An individual in neither is "unknown".
ASKS = {"review": ("ReviewByCutoff", ["NoTriggerByCutoff"]),
        "supported": ("StillSupported", ["NotSupported"]),
        "holds": ("HoldsAtCutoff", ["ExpiredByCutoff", "NotYetBegun"]),
        "stale": ("DescribesEndedState", ["DescribesLiveState"]),
        "ahead": ("AnnouncedAhead", ["NotAnnouncedAhead"]),
        "silent": ("ChangedUnannounced", ["NotChangedUnannounced"]),
        "unlisted": ("EffectiveUnrecorded", ["NotYetEffective", "ListedByCutoff"]),
        "standing": ("StandingRecord", ["SupersededRecord", "NotYetRecorded"]),
        "shown": ("ShownInForce", ["ShownEnded", "ShownNotBegun"]),
        "outdated": ("DescribesShownEnded", ["DescribesShownLive"]),
        "quiet": ("ShownUnannounced", ["NotShownUnannounced"]),
        "ingredient": ("SameIngredientRevised", ["NoSameIngredientRevised"]),
        "waiting": ("WaitingByCutoff", ["SettledByCutoff"])}
# answers that may use only records shown by the selected day
KNOWN = ("review", "supported", "standing", "shown", "outdated", "quiet", "ingredient", "waiting")
CLASSES = sorted({c for yes, no in ASKS.values() for c in [yes] + no} | {
    "EffectiveByCutoff", "RecordedByCutoff", "StandingChange", "ExcludedChange", "PublicByCutoff", "NotYetPublic",
    "SlowListing", "ReviewCandidate"})


class Inconsistent(ValueError):
    pass


def days(g):
    """ISO day -> marker, for every dated day. Raises on a malformed or repeated date."""
    out = {}
    for marker, iso in g.subject_objects(N.isoDay):
        iso = str(iso)
        if date.fromisoformat(iso).isoformat() != iso or iso in out:
            raise ValueError("ambiguous day " + iso)
        out[iso] = marker
    return out


def check_order(g):
    """Every dated day sits in one chain by ISO date; every before-edge runs forward; bounds are dated days."""
    known = days(g)
    rank = {m: i for i, m in enumerate(known[k] for k in sorted(known))}
    order = sorted(rank, key=rank.get)
    edges = set(g.subject_objects(TIME.before))
    if not set(zip(order, order[1:])) <= edges:
        raise ValueError("a link between neighbouring days is missing")
    if any(a not in rank or b not in rank or rank[a] >= rank[b] for a, b in edges):
        raise ValueError("a before-link runs backward or touches an undated day")
    for prop in (N.notBefore, N.notAfter):
        for bounded, limit in g.subject_objects(prop):
            if limit not in rank or bounded in rank:
                raise ValueError("a bound must tie an undated day to a dated day")
    if any(g.subject_objects(N.earlier)) or any(g.subject_objects(N.later)):
        raise ValueError("derived order present in input")
    return known


def select(g, iso):
    """A fresh copy with exactly one selected day."""
    marker = days(g)[iso]
    copy = rdf.Graph()
    for t in g:
        if t[1:] != (RDF.type, N.Cutoff):
            copy.add(t)
    copy.add((marker, RDF.type, N.Cutoff))
    return copy


HEAD = ("@prefix : <urn:uuid:a30f19d8-01d1-4c3f-8472-50c89c549a76#> .\n"
        "@prefix owl: <http://www.w3.org/2002/07/owl#> .\n@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .\n"
        "@prefix time: <http://www.w3.org/2006/time#> .\n")
INGREDIENT = rdf.URIRef("https://w3id.org/biolink/vocab/has_active_ingredient")
name = lambda x: ":" + str(x).split("#")[-1] if str(x).startswith(str(N)) else f"<{x}>"   # outside terms in full


def _only(subject, prop, values):
    target = "[ a owl:Class ; owl:oneOf ( " + " ".join(sorted(map(name, values))) + " ) ]" if values else "owl:Nothing"
    return f"{name(subject)} a [ a owl:Restriction ; owl:onProperty :{prop} ; owl:allValuesFrom {target} ] ."


def _kind(g, cls):
    return sorted(set(g.subjects(RDF.type, N[cls])))


def closure_text(g, records=True):
    """Closure statements as Turtle, written from the asserted links. OWL assumes a file may be incomplete; these
    lines say where this one is complete: the notices that revise a finding, the findings an entry relies on, the
    notices that can ever trigger it, its later versions, the findings a finding is independent of, the approvals a state names as its
    beginning, as the label it is known from and as its end, the drugs a finding is about, and (records=True) the corrections held for each record.
    For a drug that names an outside ingredient record: its records, the findings about it, and for each record
    the drugs that name it (a drug with no ingredient record is left open, so its answer is unknown).
    One rule per trial forbids same-trial independence; states on one line are different, and so are the drugs,
    the findings, the entries, the notices and the approvals among themselves."""
    revised = {}
    for change, finding in g.subject_objects(N.revises):
        revised.setdefault(finding, set()).add(change)
    lines = []
    for f in _kind(g, "Finding"):
        lines.append(_only(f, "revisedBy", revised.get(f, ())))
        lines.append(_only(f, "independentOf", set(g.objects(f, N.independentOf)) | set(g.subjects(N.independentOf, f))))
    for e in _kind(g, "Entry"):
        relied = set(g.objects(e, N.reliesOn))
        lines.append(_only(e, "reliesOn", relied))
        lines.append(_only(e, "triggeredBy", {c for f in relied for c in revised.get(f, ())}))
        lines.append(_only(e, "revisedInto", set(g.subjects(N.revisionOf, e))))
    if records:
        for r in sorted(set(_kind(g, "Change")) | set(_kind(g, "Approval"))):
            lines.append(_only(r, "correctedBy", set(g.objects(r, N.correctedBy)) | set(g.subjects(N.corrects, r))))
    for trial in _kind(g, "Trial"):
        same = f"[ a owl:Restriction ; owl:onProperty :fromTrial ; owl:hasValue {name(trial)} ]"
        lines.append(f"{same} rdfs:subClassOf [ a owl:Restriction ; owl:onProperty :independentOf ; "
                     f"owl:allValuesFrom [ a owl:Class ; owl:complementOf {same} ] ] .")
    for state in _kind(g, "State"):
        lines.append(_only(state, "beganWith", set(g.objects(state, N.beganWith))))
        lines.append(_only(state, "knownFrom", set(g.objects(state, N.knownFrom))))
        lines.append(_only(state, "endedWith", set(g.objects(state, N.endedWith))))
    for f in _kind(g, "Finding"):
        if (f, N.aboutDrug, None) in g:
            lines.append(_only(f, "aboutDrug", set(g.objects(f, N.aboutDrug))))
    carried = {}
    for drug in _kind(g, "Drug"):
        mine = set(g.objects(drug, INGREDIENT))
        if mine:
            for i in mine:
                carried.setdefault(i, set()).add(drug)
            about = sorted(f for f in g.subjects(N.aboutDrug, drug) if (f, RDF.type, N.Finding) in g)
            some = "[ a owl:Class ; owl:oneOf ( " + " ".join(map(name, about)) + " ) ]" if about else "owl:Nothing"
            lines.append(f"{name(drug)} a [ a owl:Restriction ; owl:onProperty <{INGREDIENT}> ; owl:allValuesFrom "
                         f"[ a owl:Class ; owl:oneOf ( {' '.join(sorted(map(name, mine)))} ) ] ] .")
            lines.append(f"{name(drug)} a [ a owl:Restriction ; owl:onProperty :subjectOf ; owl:allValuesFrom [ a owl:Class ; "
                         f"owl:unionOf ( [ a owl:Class ; owl:complementOf :Finding ] {some} ) ] ] .")
    for i in sorted(carried):
        if (i, RDF.type, OWL.NamedIndividual) not in g:      # an ingredient record added by hand becomes an individual
            lines.append(f"{name(i)} a owl:NamedIndividual, <https://w3id.org/biolink/vocab/ChemicalEntity> .")
        lines.append(_only(i, "ingredientOf", carried[i]))
    for kind in ("Drug", "Finding", "Entry", "Change", "Approval"):     # two records are never one record
        if len(_kind(g, kind)) > 1:
            lines.append("[] a owl:AllDifferent ; owl:distinctMembers ( " + " ".join(map(name, _kind(g, kind))) + " ) .")
    lines_of = {}
    for state, line in g.subject_objects(N.onLine):
        lines_of.setdefault(line, set()).add(state)
    for line in sorted(lines_of):
        if len(lines_of[line]) > 1:
            lines.append("[] a owl:AllDifferent ; owl:distinctMembers ( " + " ".join(sorted(map(name, lines_of[line]))) + " ) .")
    return "\n".join(lines) + "\n"


def integrity_text(g):
    """Statements that hold on every day, written per record, so a record that contradicts itself makes the file
    inconsistent whichever day is selected: no day is earlier than itself (the order of days is strict, so two
    different days can never be made one); no entry rests on a finding made public after the entry was opened;
    no state ends on or before the day it begins; a state that names the approval that began or ended it begins or
    ends on that approval's signature day; the limits of a bounded day are in order; no approval is shown before
    it is signed (or, for a signature day known only within limits, before its earliest limit); no correction is shown before the record it corrects; no notice is shown before it is public, or
    public before a finding it revises; a finding read from an approval is not public before that approval is
    shown; an entry rests, and a notice acts, only on findings about a drug it names."""
    known = days(g)
    exact = set(known.values())
    later = lambda d: f"[ a owl:Restriction ; owl:onProperty :later ; owl:hasValue {name(d)} ]"
    signed_by = lambda a: f"[ a owl:Restriction ; owl:onProperty [ owl:inverseOf :effectiveOn ] ; owl:hasValue {name(a)} ]"
    lines = []
    for iso in sorted(known):
        d = known[iso]
        lines.append(f"{name(d)} a [ a owl:Class ; owl:complementOf [ a owl:Restriction ; owl:onProperty :earlier ; "
                     f"owl:hasValue {name(d)} ] ] .")
    for link, edge in ((N.beganWith, "time:hasBeginning"), (N.endedWith, "time:hasEnd")):
        for state, approval in sorted(g.subject_objects(link)):
            for span in sorted(g.objects(state, TIME.hasTime)):
                lines.append(f"{name(span)} a [ a owl:Restriction ; owl:onProperty {edge} ; "
                             f"owl:allValuesFrom {signed_by(approval)} ] .")
    for e in _kind(g, "Entry"):
        for d in sorted(set(g.objects(e, N.entryOn)) & exact):
            lines.append(f"{name(e)} a [ a owl:Restriction ; owl:onProperty :reliesOn ; owl:allValuesFrom [ a owl:Restriction ; "
                         f"owl:onProperty :publicOn ; owl:allValuesFrom [ a owl:Class ; owl:complementOf {later(d)} ] ] ] .")
    for span, b in sorted(g.subject_objects(TIME.hasBeginning)):
        if b in exact:
            lines.append(f"{name(span)} a [ a owl:Restriction ; owl:onProperty time:hasEnd ; owl:allValuesFrom [ a owl:Class ; "
                         f"owl:complementOf [ a owl:Class ; owl:unionOf ( [ a owl:Class ; owl:oneOf ( {name(b)} ) ] "
                         f"[ a owl:Restriction ; owl:onProperty :earlier ; owl:hasValue {name(b)} ] ) ] ] ] .")
    for u, low in sorted(g.subject_objects(N.notBefore)):
        for high in sorted(g.objects(u, N.notAfter)):
            lines.append(f"{name(low)} a [ a owl:Class ; owl:complementOf {later(high)} ] .")
    not_before = lambda d: (f"[ a owl:Restriction ; owl:onProperty :recordedOn ; owl:allValuesFrom [ a owl:Class ; "
                            f"owl:complementOf [ a owl:Restriction ; owl:onProperty :earlier ; owl:hasValue {name(d)} ] ] ]")
    for a in _kind(g, "Approval"):                  # no approval is shown before it is signed
        for d in sorted(set(g.objects(a, N.effectiveOn)) & exact):
            lines.append(f"{name(a)} a {not_before(d)} .")
        for d in sorted(set(g.objects(a, N.effectiveOn)) - exact):       # signed on a day known only within limits:
            for low in sorted(set(g.objects(d, N.notBefore)) & exact):   # not shown before the earliest it can be
                lines.append(f"{name(a)} a {not_before(low)} .")
    for c, o in sorted(g.subject_objects(N.corrects)):   # no correction is shown before the record it corrects
        for d in sorted(set(g.objects(o, N.recordedOn)) & exact):
            lines.append(f"{name(c)} a {not_before(d)} .")
    public_from = lambda d: (f"[ a owl:Restriction ; owl:onProperty :publicOn ; owl:allValuesFrom [ a owl:Class ; "
                             f"owl:complementOf [ a owl:Restriction ; owl:onProperty :earlier ; owl:hasValue {name(d)} ] ] ]")
    for c in _kind(g, "Change"):                    # no notice is shown before it is public
        for d in sorted(set(g.objects(c, N.publicOn)) & exact):
            lines.append(f"{name(c)} a {not_before(d)} .")
    for c, f in sorted(g.subject_objects(N.revises)):    # no notice is public before a finding it revises
        for d in sorted(set(g.objects(f, N.publicOn)) & exact):
            lines.append(f"{name(c)} a {public_from(d)} .")
    for f, a in sorted(g.subject_objects(N.statedIn)):   # a finding read from an approval is not public before that approval is shown
        for d in sorted(set(g.objects(a, N.recordedOn)) & exact):
            lines.append(f"{name(f)} a {public_from(d)} .")
    about = lambda drugs: ("[ a owl:Restriction ; owl:onProperty :aboutDrug ; owl:someValuesFrom [ a owl:Class ; owl:oneOf ( "
                           + " ".join(sorted(map(name, drugs))) + " ) ] ]")
    for kind, link in (("Entry", "reliesOn"), ("Change", "revises")):   # an entry rests, and a notice acts, only on
        for x in _kind(g, kind):                                        # findings about a drug it names
            if (x, N.aboutDrug, None) in g:
                lines.append(f"{name(x)} a [ a owl:Restriction ; owl:onProperty :{link} ; "
                             f"owl:allValuesFrom {about(set(g.objects(x, N.aboutDrug)))} ] .")
    return "\n".join(lines) + "\n"


def check_records(g):
    """Refuse what a careless hand can write and a reasoner cannot see: a property this file does not declare (a
    misspelling), a record that names no drug, a link between two records that share no drug, states on one line
    that share no drug, a circle of corrections, an entry opened before the status it describes began."""
    declared = {s for k in (OWL.ObjectProperty, OWL.DatatypeProperty, OWL.AnnotationProperty) for s in g.subjects(RDF.type, k)}
    unknown = sorted({name(p) for p in g.predicates() if str(p).startswith(str(N)) and p not in declared})
    if unknown:
        raise ValueError("property not declared in this file (a misspelling?): " + " ".join(unknown))
    drugs = lambda x: set(g.objects(x, N.aboutDrug))
    bare = [name(x) for k in ("Finding", "Entry", "Change", "Approval", "State") for x in _kind(g, k) if not drugs(x)]
    if bare:
        raise ValueError("every finding, entry, notice, approval and state must name its drug (aboutDrug). Missing on: "
                         + " ".join(sorted(bare)))
    for link in ("reliesOn", "revises", "describes", "beganWith", "endedWith", "implements", "statedIn", "revisionOf",
                 "corrects", "sameActAs"):
        for a, b in sorted(g.subject_objects(N[link])):
            if not drugs(a) & drugs(b):
                raise ValueError(f"{name(a)} {link} {name(b)}: the two records share no drug")
    for line in sorted(set(g.objects(None, N.onLine))):
        if not set.intersection(*(drugs(s) for s in g.subjects(N.onLine, line))):
            raise ValueError(f"the states on {name(line)} share no drug")
    older = {}
    for c, o in g.subject_objects(N.corrects):
        older.setdefault(c, set()).add(o)
    for start in sorted(older):
        seen, todo = set(), list(older[start])
        while todo:
            x = todo.pop()
            if x == start:
                raise ValueError(f"{name(start)} is in a circle of corrections")
            if x not in seen:
                seen.add(x)
                todo.extend(older.get(x, ()))
    iso = {m: k for k, m in days(g).items()}
    for e, state in sorted(g.subject_objects(N.describes)):
        opened = [iso[d] for d in g.objects(e, N.entryOn) if d in iso]
        begun = [iso[b] for span in g.objects(state, TIME.hasTime) for b in g.objects(span, TIME.hasBeginning) if b in iso]
        if opened and begun and min(opened) < max(begun):
            raise ValueError(f"{name(e)} was opened before the status it describes ({name(state)}) began")


def seal(g):
    """A fingerprint of every plain statement in the file (no blank node), the seal itself left out. The build
    writes it; the file's own tests recompute it first, so a record changed by hand and not rebuilt is caught
    before any answer is given."""
    import hashlib
    rows = sorted("\x1f".join((str(s), str(p), str(o), str(getattr(o, "datatype", None) or ""), str(getattr(o, "language", None) or "")))
                  for s, p, o in g if p != N.sealed and not isinstance(s, rdf.BNode) and not isinstance(o, rdf.BNode))
    return hashlib.sha256("\x1e".join(rows).encode("utf8")).hexdigest()


def listing_text(g):
    """Whole days from signature to listing, for every approval that carries one exact day of each kind."""
    iso_of = {m: k for k, m in days(g).items()}
    lines = []
    for a in _kind(g, "Approval"):
        signed = [iso_of[d] for d in g.objects(a, N.effectiveOn) if d in iso_of]
        shown = [iso_of[d] for d in g.objects(a, N.recordedOn) if d in iso_of]
        if len(signed) == 1 and len(shown) == 1:
            lines.append(f"{name(a)} :daysToListing {(date.fromisoformat(shown[0]) - date.fromisoformat(signed[0])).days} .")
    return "\n".join(lines) + "\n"


def strip(g):
    """Remove every statement an earlier build wrote: class expressions asserted of an individual, the one rule
    per trial, the lists that say the records of one kind (or the states on one line) differ, each listing delay,
    the order of days, the seal."""
    def drop(node):
        for t in list(g.triples((node, None, None))):
            g.remove(t)
            if isinstance(t[2], rdf.BNode):
                drop(t[2])
    for s, o in list(g.subject_objects(RDF.type)):
        if isinstance(o, rdf.BNode) and (s, RDF.type, OWL.NamedIndividual) in g:
            g.remove((s, RDF.type, o))
            drop(o)
    for s, o in list(g.subject_objects(rdf.RDFS.subClassOf)):
        if isinstance(s, rdf.BNode) and (s, OWL.onProperty, N.fromTrial) in g and (s, OWL.hasValue, None) in g:
            g.remove((s, rdf.RDFS.subClassOf, o))
            drop(s)
            drop(o)
    for a in list(g.subjects(RDF.type, OWL.AllDifferent)):
        members = list(Collection(g, g.value(a, OWL.distinctMembers)))
        if members and any(all((m, RDF.type, N[k]) in g for m in members)
                           for k in ("State", "Drug", "Finding", "Entry", "Change", "Approval")):
            drop(a)
    g.remove((None, TIME.before, None))
    g.remove((None, N.daysToListing, None))
    g.remove((None, N.sealed, None))


def order(g):
    """Write the order of the dated days: one before-link between each day and the next."""
    known = days(g)
    chain = [known[k] for k in sorted(known)]
    for a, b in zip(chain, chain[1:]):
        g.add((a, TIME.before, b))
    return chain


def closures(g, records=True):
    return rdf.Graph().parse(data=HEAD + closure_text(g, records) + integrity_text(g) + listing_text(g), format="turtle")


def cut(g, iso):
    """The records as a reader could have had them at the end of one day. Takes a graph WITHOUT closure
    statements. Removed: every finding, notice and report appearance made public later; every notice or approval
    first shown later; every approval signed later; every entry opened later. A state stays if the approval that
    began it (or, where its first day is not held, the approval it is known from) had been shown, by any of its
    records; where the file names neither, if its first day had come. It loses
    its end, and is marked open, if no record of the approval that ended it had yet been shown; where the file names none, if its end day had not
    come. That is how a file written that day would hold it. Returns the cut graph, with fresh closure statements,
    and the names removed."""
    known = days(g)
    iso_of = {m: k for k, m in known.items()}
    def after(marker):
        if marker in iso_of:
            return iso_of[marker] > iso
        return any(iso_of[low] > iso for low in g.objects(marker, N.notBefore))
    gone = set()
    for prop, kinds in ((N.publicOn, ("Finding", "Change", "ReportAppearance")), (N.recordedOn, ("Change", "Approval")),
                        (N.effectiveOn, ("Approval",)), (N.entryOn, ("Entry",))):
        for s, d in g.subject_objects(prop):
            if after(d) and any((s, RDF.type, N[k]) in g for k in kinds):
                gone.add(s)
    drop, opened = set(), set()
    for state in sorted(g.subjects(RDF.type, N.State)):
        spans = set(g.objects(state, TIME.hasTime))
        begins = {b for span in spans for b in g.objects(span, TIME.hasBeginning)}
        ends = {(span, e) for span in spans for e in g.objects(span, TIME.hasEnd)}
        began, ended = set(g.objects(state, N.beganWith)), set(g.objects(state, N.endedWith))
        source = began or set(g.objects(state, N.knownFrom))        # the approvals a reader could know it from
        if (source and source <= gone) or (not source and any(after(b) for b in begins)):   # no record of it shown yet
            gone |= {state} | spans
        elif (ended and ended <= gone) or (not ended and any(after(e) for _, e in ends)):
            drop |= {(span, TIME.hasEnd, e) for span, e in ends}
            opened.add(state)
    return _without(g, gone, drop, opened)


def cut_signed(g, iso):
    """The records as they could have been written from every document dated by the end of one day: what was in
    effect then, whether or not anyone could yet see it. Takes a graph WITHOUT closure statements. Removed: every
    finding, notice and report appearance made public later; every notice first shown later; every approval signed
    later; every entry opened later; every state that begins later. Kept: an approval signed by the day and shown
    only later, without its later listing day. A state that ends later keeps its beginning, loses its end and is
    marked open, which is how a file written that day would hold it. A limit taken from a later document goes."""
    known = days(g)
    iso_of = {m: k for k, m in known.items()}
    def after(marker):
        if marker in iso_of:
            return iso_of[marker] > iso
        return any(iso_of[low] > iso for low in g.objects(marker, N.notBefore))
    gone, drop = set(), set()
    for prop, kinds in ((N.publicOn, ("Finding", "Change", "ReportAppearance")), (N.recordedOn, ("Change",)),
                        (N.effectiveOn, ("Approval",)), (N.entryOn, ("Entry",))):
        for s, d in g.subject_objects(prop):
            if after(d) and any((s, RDF.type, N[k]) in g for k in kinds):
                gone.add(s)
    for s, d in g.subject_objects(N.recordedOn):
        if s not in gone and after(d):
            drop.add((s, N.recordedOn, d))
            drop |= {(s, N.daysToListing, n) for n in g.objects(s, N.daysToListing)}
    for u, high in g.subject_objects(N.notAfter):     # a limit that a later document supplied
        if after(high):
            drop.add((u, N.notAfter, high))
    opened = set()
    for state in g.subjects(RDF.type, N.State):
        for span in g.objects(state, TIME.hasTime):
            if any(after(b) for b in g.objects(span, TIME.hasBeginning)):
                gone |= {state, span}
            for e in g.objects(span, TIME.hasEnd):
                if after(e):
                    drop.add((span, TIME.hasEnd, e))
                    opened.add(state)
    out, names = _without(g, gone, drop, opened - gone)
    return out, names


def _without(g, gone, drop=(), opened=()):
    """The graph without the individuals in `gone` and the statements in `drop`, with the states in `opened`
    marked open, and with fresh closure statements."""
    out = rdf.Graph()
    for prefix, ns in g.namespaces():
        out.bind(prefix, ns)
    skip = set()
    for node in g.subjects(RDF.type, OWL.Axiom):          # passages quoted on a removed link go with it
        if {g.value(node, OWL.annotatedSource), g.value(node, OWL.annotatedTarget)} & gone:
            skip.add(node)
    lists = {}
    for node, head in g.subject_objects(OWL.distinctMembers):   # lists of different individuals are rewritten
        members = list(Collection(g, head))
        cell = head
        while cell != RDF.nil:
            skip.add(cell)
            cell = g.value(cell, RDF.rest)
        skip.add(node)
        lists[node] = [m for m in members if m not in gone]
    for s, p, o in g:
        if s in gone or o in gone or s in skip or (s, p, o) in drop:
            continue
        out.add((s, p, o))
    for state in opened:
        out.add((state, RDF.type, N.OpenEnded))
    for node, members in lists.items():
        if len(members) > 1:
            fresh = rdf.BNode()
            out.add((fresh, RDF.type, OWL.AllDifferent))
            head = rdf.BNode()
            Collection(out, head, members)
            out.add((fresh, OWL.distinctMembers, head))
    for t in closures(out):
        out.add(t)
    return out, {str(x).split("#")[-1] for x in gone}


_api = None


def _jvm():
    global _api
    if not jpype.isJVMStarted():
        jpype.startJVM("-Xmx1g", classpath=[str(Path(owlready2.__file__).parent/"hermit/HermiT.jar")])
    if _api is None:
        _api = jpype.JPackage("org.semanticweb.owlapi")
    return _api


def classify(g, classes=CLASSES, hide_text=False):
    """Members of each named class under HermiT. Raises Inconsistent when the file contradicts itself."""
    api = _jvm()
    mgr = api.apibinding.OWLManager.createOWLOntologyManager()
    if hide_text:
        bare = rdf.Graph()
        for t in g:
            if not isinstance(t[2], rdf.Literal) or t[1] in (OWL.maxCardinality, OWL.maxQualifiedCardinality) \
                    or isinstance(t[2].value, int):
                bare.add(t)
        g = bare
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/"asof.ttl"
        g.serialize(destination=str(path), format="turtle")
        model = mgr.loadOntologyFromOntologyDocument(jpype.java.io.File(str(path)))
    f = mgr.getOWLDataFactory()
    engine = jpype.JClass("org.semanticweb.HermiT.Reasoner$ReasonerFactory")().createReasoner(model)
    try:
        if not engine.isConsistent():
            raise Inconsistent("inconsistent file")
        out = {}
        for cls in classes:
            node = f.getOWLClass(api.model.IRI.create(str(N[cls])))
            out[cls] = {str(e.getIRI()).split("#")[-1] for e in engine.getInstances(node, False).getFlattened()}
        return out
    finally:
        engine.dispose()
        mgr.removeOntology(model)


def ask(g, iso, classes=CLASSES, hide_text=False):
    check_order(g)
    return classify(select(g, iso), classes, hide_text)


def three(members, x, yes, no):
    """yes, no or unknown for one individual, from a proven-yes class and one or more proven-no classes."""
    if x in members[yes]:
        return "yes"
    return "no" if any(x in members[c] for c in ([no] if isinstance(no, str) else no)) else "unknown"


def answer(members, x, question):
    return three(members, x, *ASKS[question])
