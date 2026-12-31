"""Run with Java 21, JPype1==1.8.1, owlready2==0.51 and rdflib==7.6.0."""
from pathlib import Path
import jpype
import owlready2
import rdflib as rdf
import sys

source = (Path(sys.argv[1]).resolve() if len(sys.argv)==2 else
          Path(__file__).resolve().parent / "draft" / "chronos.ttl")
graph = rdf.Graph().parse(source)
jpype.startJVM(classpath=[str(Path(owlready2.__file__).parent / "hermit/HermiT.jar")])
api = jpype.JPackage("org").semanticweb.owlapi
manager = api.apibinding.OWLManager.createOWLOntologyManager()
ontology = manager.loadOntologyFromOntologyDocument(jpype.java.io.File(str(source)))
if ontology.getAxiomCount() < 100:
    raise RuntimeError("Expected a populated ontology")
profile = api.profiles.OWL2DLProfile()
report = profile.checkOntology(ontology)
if not report.isInProfile():
    raise SystemExit(str(report))
print("OWL 2 DL pass:", len(graph), "triples,", ontology.getAxiomCount(), "axioms")
lighter = {name: getattr(api.profiles, name)().checkOntology(ontology).isInProfile() for name in ("OWL2ELProfile", "OWL2QLProfile", "OWL2RLProfile")}
if any(lighter.values()):
    raise RuntimeError("The paper says the file is outside EL, QL and RL: " + str(lighter))
print("outside the OWL 2 EL, QL and RL profiles, as the paper says")
# Check the delivered Turtle directly with HermiT, before adding either control.
hermit = jpype.JClass("org.semanticweb.HermiT.Reasoner$ReasonerFactory")()
reasoner = hermit.createReasoner(ontology)
try:
    if not reasoner.isConsistent():
        raise RuntimeError("Inconsistent ontology")
    if not reasoner.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty():
        raise RuntimeError("Unexpected unsatisfiable named class")
finally:
    reasoner.dispose()
print("HermiT direct Turtle pass, consistent with no unsatisfiable named classes")

factory = manager.getOWLDataFactory()
ns = str(dict(graph.namespaces())[""])
def individual(local):
    return factory.getOWLNamedIndividual(api.model.IRI.create(ns+local))

# These endpoint individuals are explicitly distinct in the file.
conflict = factory.getOWLSameIndividualAxiom(individual("hf"),individual("ischemia"))
manager.addAxiom(ontology,conflict)
control = hermit.createReasoner(ontology)
try:
    if control.isConsistent():
        raise RuntimeError("HermiT missed the contradictory endpoint control")
finally:
    control.dispose()
    manager.removeAxiom(ontology,conflict)
print("HermiT rejected contradictory endpoint control")
# Negative control in memory only. A transitive property cannot also be asymmetric.
prop = factory.getOWLObjectProperty(api.model.IRI.create("urn:chronos:negative"))
manager.addAxiom(ontology, factory.getOWLDeclarationAxiom(prop))
manager.addAxiom(ontology, factory.getOWLTransitiveObjectPropertyAxiom(prop))
manager.addAxiom(ontology, factory.getOWLAsymmetricObjectPropertyAxiom(prop))
if profile.checkOntology(ontology).isInProfile():
    raise RuntimeError("Profile checker missed the negative control")
print("Invalid control rejected")
