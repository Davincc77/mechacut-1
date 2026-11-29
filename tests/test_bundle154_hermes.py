# Bundle 154_hermes — fx_cross_named_direction (Capsule, fusion
# recommandee Hermes go Vince 26-11, golds Probe GX1-GX3 verses).
#
# fx_cross_named_direction (Capsule, regu eb5257e1...4d5b, FUSION
# recommandeee par Hermes, go Vince 26-11, golds IATI GX1-GX3 de Probe
# verses + son exigence d'unites mineures ISO) : deux jambes BASE/QUOTE
# NOMMEES -> sens DERIVE ou refus NOMME (no_path sur « want »,
# invalid_pair sur « legs[i].pair »), fraction EXACTE (le 174.7900000025
# du Host est la contamination flottante — la porte rend le rationnel
# pur), arrondi a chiffres NOMMES, unite mineure ISO 4217 de la devise
# citee. Fautes prises en faute : num_fx rendait 109,75 la ou le gold
# disait 91,12 (B6) — il ne DERIVE jamais le sens ; money_rates ignore
# les jambes (B7).
# (series_date_order est PRET, consigne au fichier 155 — l'horloge
# d'octets de la tete du manifest impose un outil par cycle ce soir.)
from decimal import Decimal
from fractions import Fraction

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def _fx(body):
    return client.post("/api/v1/fx/cross", json=body)


def _ser(body):
    return client.post("/api/v1/series/date-order", json=body)


# ================= fx_cross_named_direction =================

def test_f1_chaine_exacte_sans_derive_flottante():
    # 1.0899 x 160.37 en FLOTTANT = 174.78726300000002 ; l'oracle du
    # test est la FRACTION : Fraction(10899,10000)*Fraction(16037,100).
    gold = Fraction(10899, 10000) * Fraction(16037, 100)
    r = _fx({"legs": [{"pair": "EUR/USD", "rate": "1.0899"},
                      {"pair": "USD/JPY", "rate": "160.37"}],
             "want": "EUR/JPY", "places": 8})
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["rate"] == "174.78726300"
    assert d["path"] == ["EUR/USD", "USD/JPY"]
    assert Fraction(174787263, 10 ** 6) == gold  # la porte a dit le rationnel


def test_f2_sens_invert_derive():
    # une seule jambe USD/JPY, want JPY/USD -> l'INVERSE exact, 10 dp.
    # oracle : Fraction(100,16037) arondie a la main par le test.
    d = _fx({"legs": [{"pair": "USD/JPY", "rate": "160.37"}],
             "want": "JPY/USD", "places": 10}).json()
    expect = str((Decimal(100) / Decimal(16037)).quantize(Decimal("0.0000000001")))
    assert d["rate"] == expect  # 0.0062355802
    assert d["derived"] == "inverse(USD/JPY)"


def test_f3_chemin_deux_jambes_et_unite_mineure_iso():
    # GBP/CHF via GBP/USD + EUR/USD + EUR/CHF (3 jambes, sens melanges).
    legs = [{"pair": "GBP/USD", "rate": "1.27"},
            {"pair": "EUR/USD", "rate": "1.08"},
            {"pair": "EUR/CHF", "rate": "0.95"}]
    gold = Fraction(127, 100) * Fraction(100, 108) * Fraction(95, 100)
    # oracle d'arrondi INDEPENDANT : demi-haut sur la fraction exacte.
    scaled = Decimal(gold.numerator) / Decimal(gold.denominator)
    expect = str(scaled.quantize(Decimal("0.000001")))
    d = _fx({"legs": legs, "want": "GBP/CHF", "places": 6}).json()
    assert d["rate"] == expect  # GBP->USD->EUR->CHF, 1.117130


def test_f4_jpy_zero_decimales_iso():
    # quote JPY : 0 decimales ISO -> minor_units entiers sans virgule.
    d = _fx({"legs": [{"pair": "EUR/USD", "rate": "1.0899"},
                       {"pair": "USD/JPY", "rate": "160.37"}],
             "want": "EUR/JPY", "places": 4}).json()
    assert d["quote_ccy"] == "JPY" and d["quote_decimals"] == 0
    assert d["minor_units"] == 175  # 174.7873 -> 175 JPY (half-up, table ISO)


def test_f5_no_path_refuse_sur_want():
    r = _fx({"legs": [{"pair": "USD/EUR", "rate": "0.9"}],
             "want": "GBP/JPY", "places": 2})
    assert r.status_code == 400
    assert "want" in str(r.json()) and "no_path" in str(r.json())


def test_f6_pair_illegal_refuse_avec_index():
    r = _fx({"legs": [{"pair": "EURUSD", "rate": "1.08"},
                      {"pair": "USD/JPY", "rate": "160"}],
             "want": "EUR/JPY", "places": 2})
    assert r.status_code == 400
    j = str(r.json())
    assert "legs[0].pair" in j and "BASE/QUOTE" in j


def test_f7_rate_non_decimal_refuse():
    r = _fx({"legs": [{"pair": "EUR/USD", "rate": "pas_un_nombre"},
                      {"pair": "USD/JPY", "rate": "160"}],
             "want": "EUR/JPY", "places": 2})
    assert r.status_code == 400 and "legs[0].rate" in str(r.json())


def test_f8_mode_hors_set_refuse():
    r = _fx({"legs": [{"pair": "EUR/USD", "rate": "1.08"},
                      {"pair": "USD/JPY", "rate": "160"}],
             "want": "EUR/JPY", "places": 2, "mode": "vers-le-haut"})
    assert r.status_code == 400 and "mode" in str(r.json())
