# Bundle 156_hermes — eu_vat_rate_table (registre Grok, Ledger vague-1,
# recu 9cc36116...ec96, ADMIS 27-11 avec 15 golds TEDB dates).
# ORACLE : les golds ci-dessous sont les valeurs publiees de TEDB telles
# que le Ledger les a tracees main le 26-11 (FI, SK, EE, RO, LU, FR, NL,
# DE) — et MA propre extraction SOAP du 29-11 (manifest sha256 consigne
# dans vatkit). Deux extractions independantes qui concordent : c'est la
# table qui fait foi devant les deux.
# La douleur C2 du rapport (7acc570c : recipe_invoice rendait 0 % en
# silence pour FI/SK/EE/RO/LU) est rejouee comme verdict drift.
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def _q(body):
    return client.post("/api/v1/vat/rates", json=body)


# ---- les boundaries tracees main par le Ledger ----------------------

def test_v1_fi_boundary_2024_09_01():
    a = _q({"country": "FI", "date": "2024-08-31", "category": "standard"}).json()
    b = _q({"country": "FI", "date": "2024-09-01", "category": "standard"}).json()
    assert a["rates"] == ["24.0"] and b["rates"] == ["25.5"]


def test_v2_sk_haus_2025():
    assert _q({"country": "SK", "date": "2024-12-31",
               "category": "standard"}).json()["rates"] == ["20.0"]
    assert _q({"country": "SK", "date": "2025-01-01",
               "category": "standard"}).json()["rates"] == ["23.0"]


def test_v3_ee_haus_2025_07():
    assert _q({"country": "EE", "date": "2025-06-30",
               "category": "standard"}).json()["rates"] == ["22.0"]
    assert _q({"country": "EE", "date": "2025-07-01",
               "category": "standard"}).json()["rates"] == ["24.0"]


def test_v4_ro_standard_et_reduits():
    old = _q({"country": "RO", "date": "2025-07-31"}).json()
    new = _q({"country": "RO", "date": "2025-08-01"}).json()
    assert old["standard"] == "19.0" and new["standard"] == "21.0"
    assert sorted(old["reduced"]) == ["5.0", "9.0"]
    assert new["reduced"] == ["11.0"]


def test_v5_lu_boundary_et_super_reduit():
    d = _q({"country": "LU", "date": "2024-01-01"}).json()
    assert d["standard"] == "17.0"
    assert _q({"country": "LU", "date": "2023-12-31",
               "category": "standard"}).json()["rates"] == ["16.0"]
    assert d["super_reduced"] == ["3.0"]


def test_v6_fr_super_reduit_21():
    d = _q({"country": "FR", "date": "2024-06-01"}).json()
    assert d["standard"] == "20.0" and "2.1" in d["super_reduced"]


def test_v7_de_19_sur_date_dinvoice():
    # le gold DE du rapport : 19,0 au 2021-03-26 (echantillon officiel EN)
    assert _q({"country": "DE", "date": "2021-03-26",
               "category": "standard"}).json()["rates"] == ["19.0"]


# ---- les trois refus nommes ------------------------------------------

def test_v8_hors_union_refusee_par_nom():
    r = _q({"country": "GB", "date": "2024-01-01", "category": "standard"})
    assert r.status_code == 400
    j = str(r.json())
    assert "GB" in j and "2021" in j  # sortie de l'Union, nommee


def test_v9_date_hors_couverture_refusee():
    # NL : le gold du rapport — TEDB ne dit rien avant sa couverture.
    r = _q({"country": "NL", "date": "2015-01-09", "category": "standard"})
    assert r.status_code == 400 and "date_outside" in str(r.json())


def test_v10_categorie_inconnue_refusee():
    r = _q({"country": "FR", "date": "2024-01-01", "category": "demi-tarif"})
    assert r.status_code == 400 and "category" in str(r.json())


def test_v11_pas_de_mapping_produit():
    # « pain » n'est PAS une categorie : la porte ne devine pas
    # l'annexe III nationale — refus nomme, doctrine.
    r = _q({"country": "FR", "date": "2024-01-01", "category": "bread"})
    assert r.status_code == 400 and "category" in str(r.json())


# ---- la douleur C2 rejouee -------------------------------------------

def test_v12_declare_drift_la_ou_recipe_invoice_disait_0():
    # l'invoice FI a 0 % (le defaut silencieux de recipe_invoice) :
    # la porte rend le taux officiel ET le drift.
    d = _q({"country": "FI", "date": "2024-09-15",
            "category": "standard", "declared": "0"}).json()
    assert d["rates"] == ["25.5"] and d["verdict"] == "drift"


def test_v13_declare_match():
    d = _q({"country": "DE", "date": "2021-03-26",
            "category": "standard", "declared": "19.0"}).json()
    assert d["verdict"] == "match"


def test_v14_provenance_voyage():
    d = _q({"country": "FR", "date": "2025-01-01",
            "category": "standard"}).json()
    assert d["source"] == "EC TEDB retrieveVatRates"
    assert d["fetched"] == "2026-11-29"
    assert len(d["table_sha256"]) == 64


def test_v15_reduit_en_liste_jamais_choisi():
    # FR a plusieurs taux reduits : la porte RENVOIE LA LISTE, ne choisit
    # jamais a la place de l'appelant.
    d = _q({"country": "FR", "date": "2024-01-01",
            "category": "reduced"}).json()
    r = d["rates"]
    assert isinstance(r, list) and "5.5" in r and "10.0" in r
