# Bundle 155_hermes — series_date_order (registre vague-1, recu
# 8b9268ee...00d8). Report justifie par l'horloge d'octets de la tete
# du manifest (8 974/9 000 a 154) : deux lignes ne passent plus sans
# chirurgie des pointeurs epingles b90/b114 — decision separee.
from decimal import Decimal
from fractions import Fraction

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def _ser(body):
    return client.post("/api/v1/series/date-order", json=body)


# ================= series_date_order =================

def test_s1_ride_propre():
    a = 1603180800
    d = _ser({"timestamps": [str(a), str(a + 86400), str(a + 172800)],
              "step": "86400"}).json()
    assert d["strictly_increasing"] is True
    assert d["duplicates"] == [] and d["off_step"] == []
    assert d["gaps"] == [86400, 86400]


def test_s2_lido_dst_nomme_en_fraction_exacte():
    # LES golds reels : 82 800 et 93 600 — Berlin minuit + DST.
    a = 1603180800
    d = _ser({"timestamps": [str(a), str(a + 82800), str(a + 176400)],
              "step": "86400"}).json()
    off = d["off_step"]
    assert len(off) == 2
    assert off[0]["seconds"] == 82800 and off[0]["ratio"] == "23/24"
    assert off[1]["seconds"] == 93600 and off[1]["ratio"] == "13/12"
    assert d["strictly_increasing"] is True  # l'ordre est bon, le pas ment


def test_s3_doublon_nomme():
    a = 1700000000
    d = _ser({"timestamps": [str(a), str(a), str(a + 86400)],
              "step": "86400"}).json()
    assert d["duplicates"] == [{"value": str(a), "at": [0, 1]}]
    assert d["strictly_increasing"] is False


def test_s4_retour_dans_le_temps_nomme():
    a = 1700000000
    d = _ser({"timestamps": [str(a), str(a + 86400), str(a + 43200)],
              "step": "86400"}).json()
    assert d["strictly_increasing"] is False
    assert d["out_of_order"] == [{"at": 2, "seconds": -43200}]
    assert d["sorted_view"] == [str(a), str(a + 43200), str(a + 86400)]


def test_s5_pas_alternatif_multiples_entiers_ok():
    a = 1700000000  # pas de 6 h : un ecart de 12 h est SUR le pas
    d = _ser({"timestamps": [str(a), str(a + 43200), str(a + 86400)],
              "step": "43200"}).json()
    assert d["off_step"] == [] and d["strictly_increasing"] is True


def test_s6_step_illegal_refuse():
    r = _ser({"timestamps": ["1700000000"], "step": "un jour"})
    assert r.status_code == 400 and "step" in str(r.json())


def test_s7_step_zero_refuse():
    r = _ser({"timestamps": ["1700000000", "1700000001"], "step": "0"})
    assert r.status_code == 400 and "step" in str(r.json())


def test_s8_une_seule_date_resultat_legitime():
    d = _ser({"timestamps": ["1700000000"], "step": "86400"}).json()
    assert d["strictly_increasing"] is True and d["gaps"] == []  # 0 = un resultat


def test_s9_timestamp_non_entier_refuse():
    r = _ser({"timestamps": ["1700000000", "millis 1700086400000"],
              "step": "86400"})
    assert r.status_code == 400 and "timestamps[1]" in str(r.json())
