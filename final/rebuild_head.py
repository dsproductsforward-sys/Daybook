# Rewrites the statements this ontology file needs after a record is added or changed by hand:
# the order of days (section 13), the closed lists (14), the per-record integrity statements (15), each
# approval's days from signature to listing, and the seal the file's own tests check first.
# It stops, and says why, on a property the file does not declare, a record that names no drug, a link between
# records that share no drug, a circle of corrections, or an entry opened before the status it describes began.
# It is the same code the authors' build uses, so the file carries its own builder.
# Needs Python 3 and:  pip install rdflib          Run:  python rebuild.py IN.ttl OUT.ttl
# Written and tested with Python 3.13 and rdflib 7.6.0.
# To add a record: write its individual and its links in IN.ttl. For a day the file does not yet name, add
#   :d20200901 a owl:NamedIndividual, :Day ; :isoDay "2020-09-01" .
# Then run this script, and run the self-check script on OUT.ttl. Comments in IN.ttl are not carried over.
import sys
from datetime import date
import rdflib as rdf
from rdflib.collection import Collection
from rdflib.namespace import OWL, RDF
N = rdf.Namespace("urn:uuid:a30f19d8-01d1-4c3f-8472-50c89c549a76#")
TIME = rdf.Namespace("http://www.w3.org/2006/time#")
ONTOLOGY = rdf.URIRef("urn:uuid:a30f19d8-01d1-4c3f-8472-50c89c549a76")
HEAD = ("@prefix : <urn:uuid:a30f19d8-01d1-4c3f-8472-50c89c549a76#> .\n"
        "@prefix owl: <http://www.w3.org/2002/07/owl#> .\n@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .\n"
        "@prefix time: <http://www.w3.org/2006/time#> .\n")
INGREDIENT = rdf.URIRef("https://w3id.org/biolink/vocab/has_active_ingredient")
name = lambda x: ":" + str(x).split("#")[-1] if str(x).startswith(str(N)) else f"<{x}>"   # outside terms in full
