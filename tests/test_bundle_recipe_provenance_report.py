# Bundle recipe_provenance_report — recipe_compose file_identify + pdf_provenance.
# Golds = les 2 exemples du contrat (suite integrite academique, Vince 2026-12-01)
# rejoues MOT POUR MOT. La recette identifie le type reel d'un fichier par ses
# octets magiques, puis (si PDF) lit la provenance producer/created/modified.
# Provenance, jamais auteur : les octets ne sont ni stockes ni lus comme texte.
from fastapi.testclient import TestClient

import main

client = TestClient(main.app)


def test_recipe_provenance_report_pdf_header_no_metadata():
    # Gold 1 (contrat, mot pour mot) : un entete PDF de 9 octets s'identifie
    # comme PDF mais n'a ni producer ni dates a lire — dit comme tel, jamais
    # une erreur.
    r = client.post("/api/v1/recipe/provenance-report",
                    json={"blob": "JVBERi0xLjQK"})
    assert r.status_code == 200, r.text
    b = r.json()
    assert b["detected"] == "application/pdf"
    assert b["typical_ext"] == "pdf"
    assert b["signature_hex"] == "255044462d"
    assert b["provenance"] == {"producer": None, "created": None,
                               "modified": None}
    assert b["note"] == ("a 9-byte PDF header identifies as PDF but has "
                         "no producer/dates to read — said as such, "
                         "never an error")


def test_recipe_provenance_report_blob_required():
    # Gold 2 (contrat, refus mot pour mot) : blob absent est un refus nomme,
    # jamais une erreur muette. Le `expected` est l'additif du single-door
    # bad_request (promesse de reparation), la colonne field/message est le
    # contrat.
    r = client.post("/api/v1/recipe/provenance-report", json={"blob": None})
    assert r.status_code == 400, r.text
    b = r.json()
    assert b["error"] == "invalid_input"
    assert len(b["errors"]) == 1
    e = b["errors"][0]
    assert e["field"] == "blob"
    assert e["message"] == ("blob required — base64 file bytes "
                            "(magic-number sniffing only, content never "
                            "stored)")
