# Bundle 161_hermes — FUSION sec_13f_value_unit (ruling owner 29-11
# « fond »). La capacite survit sans porte neuve :
#  - le « total avec 1 en trop » et le « x1000 mixte » sont deja rendus
#    par les intervalles de rounded_figure_consistency (bundle 160 :
#    sum/contact-boundary = cas X8 exact ; step 1000 vs step 1 = le
#    drift d'echelle) ;
#  - ce qui n'existait pas : LA REGLE DATEE (milliers avant le
#    2023-01-03, dollars entiers ensuite — SEC Rel. IA-5931). Elle vit
#    desormais comme champ `rule` + `filing_date` de la MEME porte.
# Golds traces main depuis l'amendement cite ; date d'effet = 2023-01-03.
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def _q(body):
    return client.post("/api/v1/num/rounded-consistency", json=body)


def test_f1_rule_avant():
    j = _q({"claim": "5000", "op": "identity", "rule": "sec_13f",
            "inputs": [{"value": "5000", "step": "1"}],
            "filing_date": "2022-12-30"}).json()
    assert j["unit_rule"]["required"] == "thousands of USD"
    assert "IA-5931" in j["unit_rule"]["cite"]
    assert j["verdict"] == "consistent"


def test_f2_regle_apres():
    j = _q({"claim": "5000", "op": "identity", "rule": "sec_13f",
            "inputs": [{"value": "5000", "step": "1"}],
            "filing_date": "2023-01-03"}).json()
    assert j["unit_rule"]["required"] == "whole USD"


def test_f3_derive_echelle_x1000_nommee():
    # le depot X8 a echelle mixte : lignes declarees au pas 1 alors que
    # la regle datee exige les milliers AVANT 2023-01-03 -> drift nomme,
    # et la claim en dollars contre somme en milliers = intervalle hors
    # de 1000 fois.
    r = _q({"claim": "5000000", "op": "identity", "rule": "sec_13f",
            "inputs": [{"value": "5000", "step": "1"}],
            "filing_date": "2022-06-30"})
    j = r.json()
    assert j["verdict"] == "contradicted"
    from fractions import Fraction
    assert Fraction(j["gap"]) == Fraction(9989999, 2)


def test_f4_rule_inconnue_refusee():
    r = _q({"claim": "1", "op": "identity", "rule": "sec_10k",
            "inputs": [{"value": "1", "step": "1"}],
            "filing_date": "2024-01-01"})
    assert r.status_code == 400
    assert "rule" in str(r.json())


def test_f5_rule_sans_date_refusee():
    # une regle datee sans date de depot est inevaluable : refus nomme,
    # la porte ne choisit pas l'epoque a la place de l'appelant.
    r = _q({"claim": "1", "op": "identity", "rule": "sec_13f",
            "inputs": [{"value": "1", "step": "1"}]})
    assert r.status_code == 400
    assert "filing_date" in str(r.json())


def test_f6_pas_rule_inchange():
    # les appels sans rule rendent EXACTEMENT comme au bundle 160 (non-
    # regression de la fusion).
    j = _q({"claim": "219425", "claim_step": "1", "op": "identity",
            "inputs": [{"value": "219424", "step": "1"}]}).json()
    assert j["verdict"] == "consistent" and "unit_rule" not in j
