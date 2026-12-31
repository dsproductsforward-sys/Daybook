# Removes the future from this ontology file and checks that no answer moves. Nothing else is needed.
# Needs Python 3, Java, and:  pip install rdflib owlready2      Run:  python leaktest.py FILE.ttl
# Written and tested with Python 3.13, rdflib 7.6.0, owlready2 0.51 (which brings HermiT) and Java 21.
# For every real day that carries an expected answer it makes two smaller copies of the file:
#   KNOWN copy: without every record made public, shown, signed or opened after that day. A state stays if the
#     approval that began it had been shown; its end goes, and it is marked open, if the approval that ended it
#     had not been shown.
#   IN EFFECT copy: without every record dated after that day; approvals signed by the day stay, shown or not.
#     A state that ends later keeps its beginning, loses its end and is marked open.
# In each copy the closing statements are rewritten from what is left, as the build script would write them.
# Then HermiT answers on the whole file and on each copy, and every answer about a record still in the copy is
# compared. A record that is not in the copy did not exist for a reader that day. The whole file still answers
# about it, looking back; those answers are counted apart, and none of them may be yes.
# It runs HermiT three times for each real day, one after another: allow half an hour or more.
# The functions below are the ones the authors' build runs.
import sys, tempfile
from datetime import date
import rdflib as rdf
import owlready2
from rdflib.collection import Collection
from rdflib.namespace import OWL, RDF
NS = "urn:uuid:a30f19d8-01d1-4c3f-8472-50c89c549a76#"
N = rdf.Namespace(NS)
TIME = rdf.Namespace("http://www.w3.org/2006/time#")
HEAD = ("@prefix : <urn:uuid:a30f19d8-01d1-4c3f-8472-50c89c549a76#> .\n"
        "@prefix owl: <http://www.w3.org/2002/07/owl#> .\n@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .\n"
        "@prefix time: <http://www.w3.org/2006/time#> .\n")
INGREDIENT = rdf.URIRef("https://w3id.org/biolink/vocab/has_active_ingredient")
name = lambda x: ":" + str(x).split("#")[-1] if str(x).startswith(str(N)) else f"<{x}>"   # outside terms in full
