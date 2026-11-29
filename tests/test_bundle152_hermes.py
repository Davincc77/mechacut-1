# Bundle 152_hermes — energy_class_eu (registre Grok S3 Host, recu
# bf62a512...7c92, ADMIS 27-11). Les tables d'intervalles VIVENT dans le
# contrat (prelevées 29-11 dans les couches de texte des reglements EUR-Lex
# eux-memes : PDF CELEX 32019R2013 / 32019R2014 / 32019R2015 / 32019R2016 /
# 32021R0340, cites aux cartes). Convention de bornes PAR table (2019/2014
# et 2019/2016 : borne haute inclue ; 2019/2013 et 2019/2015 : borne basse
# inclue). Le TROU publie de 2019/2016 (41 < EEI <= 42 sans classe) est
# rendu NOMME, pas comble a la place du legislateur ; 2021/340 le comble.
# Les trois golds du rapport Host sont rejoues : 52,0 -> A (lavatrice,
# borne haute inclue, EPREL 2581648) ; 101,86 -> F vs E declare (la
# Douleur reelle 1593520, NMLS oublie) ; 0,8987 -> F (G11 ecran) ; et
# G7 version-dependant (41,5 : trou en 2019/2016, B en 2021/340).
# ORACLES : les bandes ci-dessous sont recopiees des tableaux du reglement
# (texte officiel), jamais du module.
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def _p(body):
    return client.post("/api/v1/energy/class", json=body)


# ---- 2019/2013 ecrans (borne basse inclue) -------------------------

def test_e1_ecran_g08987_est_f():
    # gold G11 du Host : 0,8987 -> F (0,75 <= EEI < 0,90)
    r = _p({"group": "2019/2013", "index": "0.8987"})
    assert r.status_code == 200 and r.json()["class"] == "F"


def test_e2_ecran_030_est_b_pas_a():
    # table 2019/2013 : A = EEI < 0,30 ; B = 0,30 <= EEI < 0,40
    assert _p({"group": "2019/2013", "index": "0.30"}).json()["class"] == "B"


def test_e3_ecran_090_est_g():
    assert _p({"group": "2019/2013", "index": "0.90"}).json()["class"] == "G"


# ---- 2019/2014 lave-linge (borne HAUTE inclue) ----------------------

def test_e4_lave_linge_52_est_a():
    # EPREL 2581648 : EEIw 52,0 -> A (A = EEIw <= 52 ; B = 52 < ... <= 60)
    d = _p({"group": "2019/2014", "index": "52"}).json()
    assert d["class"] == "A" and d["bound"] == "upper-inclusive"


def test_e5_lave_linge_521_est_b():
    assert _p({"group": "2019/2014", "index": "52.1"}).json()["class"] == "B"


def test_e6_lave_linge_102_est_f():
    assert _p({"group": "2019/2014", "index": "102"}).json()["class"] == "F"


# ---- 2019/2015 sources lumineuses (borne basse inclue) --------------

def test_e7_la_douleur_1593520_rejouee():
    # etaTM = 990/9 x 0,926 = 101,86 : la fiche publiee dit E, la table
    # rend F. C'est LE finding reel du segment (NMLS facteur oublie).
    d = _p({"group": "2019/2015", "index": "101.86",
            "declared": "E"}).json()
    assert d["class"] == "F" and d["verdict"] == "drift"


def test_e8_meme_valeur_sans_facteur_est_e_exact():
    # 990/9 x 1,000 = 110 pile : E commence a 110 (basse inclue)
    d = _p({"group": "2019/2015", "index": "110"}).json()
    assert d["class"] == "E"


def test_e9_eta_210_est_a():
    assert _p({"group": "2019/2015", "index": "210"}).json()["class"] == "A"


def test_e10_declare_ok_quand_egal():
    d = _p({"group": "2019/2015", "index": "84.9",
            "declared": "G"}).json()
    assert d["verdict"] == "match"


# ---- 2019/2016 menagers : LE TROU PUBLIE, rendu nomme ---------------

def test_e11_trou_2019_2016():
    # table ORIGINALE : A <= 41 puis B = 42 < EEI <= 51 — rien entre.
    d = _p({"group": "2019/2016", "index": "41.5"}).json()
    assert d["class"] is None
    assert "no_class" in str(d["flags"])


def test_e12_g7_version_dependant():
    # la MEME valeur, deux versions de table : 2019/2016 (trou) vs
    # 2021/340 (B — le reglement modificateur a ecrit « 41 < »).
    a = _p({"group": "2019/2016", "index": "41.5"}).json()
    b = _p({"group": "2021/340", "index": "41.5"}).json()
    assert a["class"] is None and b["class"] == "B"


def test_e13_menager_41_a_et_42_dans_le_trou():
    # table publiee : A = « EEI <= 41 », B = « 42 < EEI » — donc 42 LUI
    # AUSSI est sans classe (le trou dit par le Host est 41 < EEI <= 42).
    assert _p({"group": "2019/2016", "index": "41"}).json()["class"] == "A"
    d = _p({"group": "2019/2016", "index": "42"}).json()
    assert d["class"] is None and "no_class" in str(d["flags"])
    assert _p({"group": "2019/2016", "index": "42.1"}).json()["class"] == "B"


def test_e14_menager_125_f_1251_g():
    assert _p({"group": "2019/2016", "index": "125"}).json()["class"] == "F"
    assert _p({"group": "2019/2016", "index": "125.1"}).json()["class"] == "G"


# ---- refus nommes ----------------------------------------------------

def test_e15_groupe_hors_set_refuse_par_nom():
    r = _p({"group": "2019/2017", "index": "10"})
    assert r.status_code == 400
    assert "2019/2017" in str(r.json())


def test_e16_index_non_decimal_refuse():
    r = _p({"group": "2019/2015", "index": "dix"})
    assert r.status_code == 400 and "index" in str(r.json())


def test_e17_index_negatif_refuse():
    r = _p({"group": "2019/2015", "index": "-1"})
    assert r.status_code == 400 and "index" in str(r.json())


def test_e18_declared_illegal_refuse_par_nom():
    r = _p({"group": "2019/2014", "index": "50", "declared": "H"})
    assert r.status_code == 400 and "declared" in str(r.json())


def test_e19_exactitude_decimal_pas_flottant():
    # 0.1+0.2 en flottant ne fait pas 0.3 ; la porte compare en DECIMAL :
    # 0.30 doit tomber pile sur la borne B des l'ecran.
    d = _p({"group": "2019/2013", "index": "0.3"}).json()
    assert d["class"] == "B" and d["applied_band"].startswith("0,30 ≤ EEI")
