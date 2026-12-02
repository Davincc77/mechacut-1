"""Bundle 166 — /num/basis-points: rate-scale converter + the
percentage-point-vs-percent-change naming.

Golds traced BY HAND (never copied from the module) from the closed
definitions:
  1 bp = 0.01 % = 0.0001 (fraction) = 0.1 ‰   (investor.gov / Wikipedia)
  1 %  = 10 ‰ ; 1.0 fraction = 100 %.

Oracle: every expected number is computed by hand on the factors above,
never read back from the implementation.
"""
import pytest
from fastapi.testclient import TestClient

import main as m

client = TestClient(m.app)


def _post(url, body):
    r = client.post(url, json=body)
    return r.status_code, r.json()


# ------------------------------------------------------- module-level golds
def test_convert_bp_to_all():
    from basispointskit import basis_points_convert
    out = basis_points_convert("25", "bp")
    assert out["percent"] == "0.25"
    assert out["basis_points"] == "25"
    assert out["fraction"] == "0.0025"
    assert out["permille"] == "2.5"


def test_convert_percent_to_all():
    from basispointskit import basis_points_convert
    out = basis_points_convert("1.5", "percent")
    assert out["basis_points"] == "150"
    assert out["fraction"] == "0.015"
    assert out["permille"] == "15"
    assert out["percent"] == "1.5"


def test_convert_fraction_to_all():
    from basispointskit import basis_points_convert
    out = basis_points_convert("0.03", "fraction")
    assert out["percent"] == "3"
    assert out["basis_points"] == "300"
    assert out["permille"] == "30"


def test_convert_alias_bps_same_as_bp():
    from basispointskit import basis_points_convert
    a = basis_points_convert("800", "bps")
    b = basis_points_convert("800", "basis_point")
    assert a == b
    assert a["percent"] == "8"


def test_diff_points_and_relative():
    from basispointskit import basis_points_diff
    out = basis_points_diff("10", "11")
    # 10 % -> 11 % : +1.00 point, +100 basis, +10 % relative.
    assert out["percentage_points"] == "1"
    assert out["percentage_points_basis"] == "100"
    assert out["percent_change"] == "10"


def test_diff_basis_points_exact():
    from basispointskit import basis_points_diff
    # 4.5 % -> 4.6 % = +0.1 point = +10 bp ; relative = 0.1/4.5*100 =
    # 2.222...% (récurrent) — Decimal exact rend la fraction exacte.
    out = basis_points_diff("4.5", "4.6")
    assert out["percentage_points"] == "0.1"
    assert out["percentage_points_basis"] == "10"
    assert out["percent_change"].startswith("2.222")


def test_diff_mixed_units_bp_to_percent():
    from basispointskit import basis_points_diff
    # de 250 bp à 3 % : 250 bp = 2.5 % ; 3 % - 2.5 % = +0.5 pt = +50 bp.
    out = basis_points_diff("250", "3", from_unit="bp", to_unit="percent")
    assert out["from_rate"]["percent"] == "2.5"
    assert out["to_rate"]["percent"] == "3"
    assert out["percentage_points"] == "0.5"
    assert out["percentage_points_basis"] == "50"
    assert out["percent_change"] == "20"


def test_diff_zero_from_undefined_relative():
    from basispointskit import basis_points_diff
    out = basis_points_diff("0", "2")
    assert out["percentage_points"] == "2"
    assert out["percent_change"] is None
    assert "undefined" in out["note"]


def test_diff_equal_rates_note():
    from basispointskit import basis_points_diff
    out = basis_points_diff("5", "5")
    assert out["percentage_points"] == "0"
    assert out["percent_change"] == "0"
    assert "zero percent change" in out["note"]


def test_refusal_unknown_unit():
    from basispointskit import basis_points_convert, BasisPointError
    with pytest.raises(BasisPointError):
        basis_points_convert("3", "furlong")


def test_refusal_boolean_value():
    from basispointskit import basis_points_convert, BasisPointError
    with pytest.raises(BasisPointError):
        basis_points_convert(True, "percent")


# ---------------------------------------------------------- HTTP golds (wired)
def test_http_convert():
    code, body = _post("/api/v1/num/basis-points",
                       {"op": "convert", "value": "25", "unit": "bp"})
    assert code == 200
    assert body["percent"] == "0.25"
    assert body["basis_points"] == "25"


def test_http_diff():
    code, body = _post("/api/v1/num/basis-points",
                       {"op": "diff", "from_rate": "10", "to_rate": "11"})
    assert code == 200
    assert body["percentage_points"] == "1"
    assert body["percent_change"] == "10"


def test_http_diff_mixed_units():
    code, body = _post("/api/v1/num/basis-points",
                       {"op": "diff", "from_rate": "250", "from_unit": "bp",
                        "to_rate": "3", "to_unit": "percent"})
    assert code == 200
    assert body["percentage_points"] == "0.5"


def test_http_400_bad_unit():
    code, body = _post("/api/v1/num/basis-points",
                       {"op": "convert", "value": "3", "unit": "furlong"})
    assert code == 400
    assert body["error"] == "invalid_input"


def test_http_400_missing_op():
    code, body = _post("/api/v1/num/basis-points", {"value": "3"})
    assert code == 400
    assert body["error"] == "invalid_input"
    assert any("op" in f["field"] for f in body["errors"])


def test_determinism_same_bytes():
    payload = {"op": "diff", "from_rate": "4.5", "to_rate": "4.6"}
    _, b1 = _post("/api/v1/num/basis-points", payload)
    _, b2 = _post("/api/v1/num/basis-points", payload)
    assert b1 == b2


# ------------------------------------------------- routeur (needles x3 langs)
def test_route_en_basis_points():
    r = client.get("/route", params={"q": "convert 25 basis points to percent"})
    tools = r.json()["tools"]
    assert tools and tools[0]["tool"] == "money_basispoints"


def test_route_fr_points_de_base():
    r = client.get("/route", params={"q": "25 points de base en pour cent"})
    tools = r.json()["tools"]
    assert tools and tools[0]["tool"] == "money_basispoints"


def test_route_pt_pontos_base():
    r = client.get("/route", params={"q": "converter pontos base taxa em percentual"})
    tools = r.json()["tools"]
    assert tools and tools[0]["tool"] == "money_basispoints"
