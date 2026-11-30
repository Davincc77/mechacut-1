# Bundle 159_hermes — utc_tt_offset_named_table (registre Host vague-2,
# recu bc9e1f2e, ADMIS 27-11 CONDITION SIGNEE : « la réponse DOIT nommer
# la Vintage de la table TT-UTC/fiscales (IERS), sinon refus d'émettre »).
# TABLE MAISON : USNO tai-utc.dat, récupéré 29-11, sha256
# 3524e1ae34d67e858873a89e59983bbc5bd100221da898e796c1b36036a310c3,
# 41 lignes. Golds traces MAIN depuis la formule de la ligne (base +
# (MJD-ref) x rate, Decimal exact) — et non depuis le gold du proposeur
# (7.57531125 « 1969 » non rejouable a une date propre depuis le
# fichier ; ecart consigne au registre).
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def _q(utc):
    return client.post("/api/v1/time/tai-utc", json={"utc": utc}).json()


VINTAGE_SHA = ("3524e1ae34d67e858873a89e59983bbc5bd100221da898e796c1"
               "b36036a310c3")


# ---- regime lineaire 1961-1971 (drift) ----

def test_u1_drift_1969_trace_maison():
    # main : ligne « 1968 FEB 1 = 4.2131700 + (MJD-39126) x 0.002592 »
    # MJD(1969-01-01)=40222 -> 4.2131700 + 1096 x 0.002592 = 7.0540020
    d = _q("1969-01-01")
    assert d["tai_utc"] == "7.0540020"
    assert d["tt_utc"] == "39.2380020"  # + 32.184 exact
    assert d["mjd"] == 40222
    assert d["row"] == "1968 FEB 1"


def test_u2_epoch_1962():
    # la ligne 1962 JAN 1 a sa propre ref (MJD 37665) : base = 1.8458580
    d = _q("1962-01-01")
    assert d["tai_utc"] == "1.8458580"
    assert d["tt_utc"] == "34.0298580"


def test_u3_saut_de_1968():
    # 1967-12-31 vs 1968-02-01 : la ligne nouvelle REBASE la valeur
    # (le fichier dit 4.2131700 de ref 39126 a partir du 1968-02-01 :
    # a MJD 39887 = 6.1856820), la continuité interne est un fait du
    # fichier, pas une hypothèse.
    d = _q("1968-02-01")
    assert d["tai_utc"] == "6.1856820"


def test_u4_1972_base_exacte():
    d = _q("1972-01-01")
    assert d["tai_utc"] == "10.0"
    assert d["tt_utc"] == "42.184"


# ---- regime entier 1972+ ----

def test_u5_trente_sept_2021():
    # gold proposeur CONFIRMÉ maison : 2021 -> 37 / 69.184
    d = _q("2021-06-15")
    assert d["tai_utc"] == "37.0" and d["tt_utc"] == "69.184"


def test_u6_seconde_intercalaire_valide():
    # 2016-12-31T23:59:60 : la 27e et derniere seconde intercalaire a
    # EU LIEU ; pendant :60 l'offset est encore l'ANCIEN (36), la
    # bascule se lit a 00:00:00.
    d = _q("2016-12-31T23:59:60Z")
    assert d["tai_utc"] == "36.0"
    assert d["leap_second"] == "in_progress"


def test_u7_bascule_minuit():
    d = _q("2017-01-01T00:00:00Z")
    assert d["tai_utc"] == "37.0"


def test_u8_seconde_fantasme_refusee_par_nom():
    # 2015-12-31 : seconde intercalaire ANNONCEE puis ANNULEE (Bulletin
    # C 49) — ce 23:59:60 n'a jamais existe. La porte le dit.
    r = client.post("/api/v1/time/tai-utc",
                    json={"utc": "2015-12-31T23:59:60Z"})
    assert r.status_code == 400
    j = str(r.json())
    assert "2015-12-31" in j and "annulee" in j.lower() or "no leap" in j


# ---- couverture ----

def test_u9_avant_1961_refuse():
    r = client.post("/api/v1/time/tai-utc", json={"utc": "1958-01-01"})
    assert r.status_code == 400 and "1961" in str(r.json())


def test_u10_apres_derniere_ligne_continuation_nommee():
    # depuis 2017-01-01 : plus aucune seconde intercalaire emise ; la
    # valeur 37 continue, et la porte le DIT (CGPM 2026 : suppression
    # actee au 2027-05-20) — continuation nommee, pas prediction muette.
    d = _q("2026-11-29")
    assert d["tai_utc"] == "37.0"
    assert d.get("last_row") == "2017 JAN 1"
    assert "no leap second issued since" in d.get("note", "")


# ---- LA CONDITION SIGNEE ----

def test_u11_vintage_obligatoire():
    d = _q("1969-01-01")
    v = d["vintage"]
    assert v["source"] == "USNO tai-utc.dat"
    assert v["sha256"] == VINTAGE_SHA
    assert v["retrieved"] == "2026-11-29"
    assert v["n_rows"] == 41


def test_u12_tt_note_epoche():
    # TT definie en 1977 ; avant, TT=TAI+32.184 est la definition
    # retroactive (IAU) — la porte le nomme, ne le cache pas.
    d = _q("1969-01-01")
    assert "retroactive" in d.get("tt_note", "")
