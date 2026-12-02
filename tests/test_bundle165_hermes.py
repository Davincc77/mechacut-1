"""Bundle 165 — /money/copy-check: transcription guard for a monetary figure.

Golds traced BY HAND (never copied from the module). The claim: an agent that
copies a monetary figure from a source corrupts it silently and confidently —
r/LangChain 1p4u6tj (« approved 5,000 instead of 500 »), r/AI_Agents 1qoidvo
(« 200% price increase from a currency symbol »). Both are deterministic: a
Decimal and an ISO 4217 code. This gate names the corruption.

Oracle: the verdict and the factor are computed by hand on Decimal arithmetic
and the ISO 4217 / symbol tables — never read back from the implementation.
"""
import pytest
from fastapi.testclient import TestClient

import main as m

client = TestClient(m.app)


def _post(url, body):
    r = client.post(url, json=body)
    return r.status_code, r.json()


# ------------------------------------------------------- module-level golds
def test_match_same_amount_currency():
    from copycheckkit import money_copy_check
    out = money_copy_check({"amount": 500, "currency": "USD"},
                           {"amount": 500, "currency": "USD"})
    assert out["verdict"] == "MATCH"


def test_magnitude_error_dropped_zero_x10():
    from copycheckkit import money_copy_check
    # 5000 = 500 × 10 — a zero added. factor 10, power 10^1.
    out = money_copy_check({"amount": 5000, "currency": "USD"},
                           {"amount": 500, "currency": "USD"})
    assert out["verdict"] == "MAGNITUDE_ERROR"
    assert out["power_of_ten"] == 1
    assert out["factor"] == "10"


def test_magnitude_error_down_x01():
    from copycheckkit import money_copy_check
    # 50 = 500 / 10 — a zero dropped. factor 0.1, power 10^-1.
    out = money_copy_check({"amount": 50, "currency": "USD"},
                           {"amount": 500, "currency": "USD"})
    assert out["verdict"] == "MAGNITUDE_ERROR"
    assert out["power_of_ten"] == -1


def test_magnitude_error_decimal_shift_x100():
    from copycheckkit import money_copy_check
    # 123456 = 1234.56 × 100 — decimal point moved two places.
    out = money_copy_check({"amount": 123456, "currency": "USD"},
                           {"amount": 1234.56, "currency": "USD"})
    assert out["verdict"] == "MAGNITUDE_ERROR"
    assert out["power_of_ten"] == 2


def test_currency_mismatch_same_digits():
    from copycheckkit import money_copy_check
    # 200 USD vs 200 EUR — same digits, different money (the +200% class).
    out = money_copy_check({"amount": 200, "currency": "USD"},
                           {"amount": 200, "currency": "EUR"})
    assert out["verdict"] == "CURRENCY_MISMATCH"


def test_currency_mismatch_symbol_vs_code():
    from copycheckkit import money_copy_check
    # R$ resolves to BRL; USD differs.
    out = money_copy_check({"amount": 500, "currency": "R$"},
                           {"amount": 500, "currency": "USD"})
    assert out["verdict"] == "CURRENCY_MISMATCH"


def test_currency_euro_symbol_resolves():
    from copycheckkit import money_copy_check
    # € -> EUR, R$ -> BRL: differs.
    out = money_copy_check({"amount": 500, "currency": "€"},
                           {"amount": 500, "currency": "R$"})
    assert out["verdict"] == "CURRENCY_MISMATCH"


def test_sign_flip():
    from copycheckkit import money_copy_check
    out = money_copy_check({"amount": -500, "currency": "USD"},
                           {"amount": 500, "currency": "USD"})
    assert out["verdict"] == "SIGN_FLIP"


def test_mismatch_not_power_of_ten():
    from copycheckkit import money_copy_check
    # 750 vs 500 = ×1.5, not a power of ten, not a sign flip.
    out = money_copy_check({"amount": 750, "currency": "USD"},
                           {"amount": 500, "currency": "USD"})
    assert out["verdict"] == "MISMATCH"


def test_refusal_unknown_currency():
    from copycheckkit import money_copy_check, CopyCheckError
    with pytest.raises(CopyCheckError):
        money_copy_check({"amount": 500, "currency": "XYZ"},
                         {"amount": 500, "currency": "USD"})


def test_refusal_ambiguous_amount_string():
    from copycheckkit import money_copy_check, CopyCheckError
    # "5,000" is ambiguous (5000 or 5.000); refused with both readings.
    from copycheckkit import _amount
    with pytest.raises(CopyCheckError):
        _amount("5,000", "claim.amount")


# ---------------------------------------------------------- HTTP golds (wired)
def test_http_match():
    code, body = _post(
        "/api/v1/money/copy-check",
        {"claim": {"amount": 500, "currency": "USD"},
         "source": {"amount": 500, "currency": "USD"}})
    assert code == 200
    assert body["verdict"] == "MATCH"


def test_http_magnitude_error():
    code, body = _post(
        "/api/v1/money/copy-check",
        {"claim": {"amount": "5000", "currency": "USD"},
         "source": {"amount": 500, "currency": "USD"}})
    assert code == 200
    assert body["verdict"] == "MAGNITUDE_ERROR"
    assert body["factor"] == "10"


def test_http_currency_mismatch():
    code, body = _post(
        "/api/v1/money/copy-check",
        {"claim": {"amount": 200, "currency": "USD"},
         "source": {"amount": 200, "currency": "EUR"}})
    assert code == 200
    assert body["verdict"] == "CURRENCY_MISMATCH"


def test_http_400_names_field():
    code, body = _post(
        "/api/v1/money/copy-check",
        {"claim": {"amount": 500, "currency": "XYZ"},
         "source": {"amount": 500, "currency": "USD"}})
    assert code == 400
    assert body["error"] == "invalid_input"


def test_determinism_same_bytes():
    payload = {"claim": {"amount": 5000, "currency": "USD"},
               "source": {"amount": 500, "currency": "USD"}}
    _, b1 = _post("/api/v1/money/copy-check", payload)
    _, b2 = _post("/api/v1/money/copy-check", payload)
    assert b1 == b2


# ------------------------------------------------- routeur (needles x3 langs)
def test_route_en_copy_check():
    r = client.get("/route", params={"q": "did I copy that amount right zero"})
    tools = r.json()["tools"]
    assert tools and tools[0]["tool"] == "money_copycheck"


def test_route_fr_copie_devise():
    r = client.get("/route", params={"q": "copié montant devise faux zéro"})
    tools = r.json()["tools"]
    assert tools and tools[0]["tool"] == "money_copycheck"


def test_route_pt_copiar_valor():
    r = client.get("/route", params={"q": "copiar valor moeda trocada"})
    tools = r.json()["tools"]
    assert tools and tools[0]["tool"] == "money_copycheck"
