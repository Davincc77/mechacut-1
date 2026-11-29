# -*- coding: utf-8 -*-
"""Bundle 149 — sepa_ci joins /id/checkdigit (the SEPA Creditor Identifier,
ISO 20022 AT-02, EPC262-08). The deterministic core a small model gets
wrong CONFIANTLY: the ISO 7064 MOD 97-10 check digits in positions 3-4,
computed over the NATIONAL identifier with the country code and two zeroes
appended, with the business code (positions 5-7) EXCLUDED from the sum.

Gold values are traced from THREE independent published sources, never
copied from digitkit:

  - EPC262-08 v12.0 (05-10-2025) §8.1.15 Malta worked example: national
    670169305T + MT + 00 -> 67016930529222900 -> mod 97 = 48 -> check 50
    -> CI MT50ZZZ670169305T. This is the ONLY arithmetic example in the
    spec.
  - python-stdnum eu.at_02: calc_check_digits('ESXXZZZ47690558N') == '23'
    (validate('ES23ZZZ47690558N') is canonical).
  - Rust crate `sepa` (docs.rs/sepa/creditor_id): DE00ZZZ09999999999 has
    "wrong check digits (correct is DE98)".

The EPC's per-country "Structure" examples AT97ZZZ01234567890 and
BE78ZZZ050D000000008 carry check digits that are NOT the mod-97-10
results — they are format illustrations (same class as the MRN annex
field-table examples, refused as golds and the divergence rendered).
"""

import hashlib
import json
import sys

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, ".")
import digitkit
import main

client = TestClient(main.app)
main.RATE_LIMIT = 10 ** 9


# ------------------------------------------------ independent oracle
def _mod97(s):
    r = 0
    for start in range(0, len(s), 9):
        r = int(str(r) + s[start:start + 9]) % 97
    return r


def _b10(s):
    return "".join(str(ord(c.upper()) - 55) if c.isalpha() else c for c in s)


def _check(national, country):
    """EPC262-08 preliminary steps I-V, replayed by hand here."""
    return 98 - _mod97(_b10(national + country + "00"))


# ---------------------------------------------------------------- check
def test_epc_malta_worked_example_valid():
    """The ONE arithmetic example in the spec must validate."""
    assert _check("670169305T", "MT") == 50
    r = digitkit.checkdigit(mode="check", value="MT50ZZZ670169305T",
                            scheme="sepa_ci")
    assert r["checksum_valid"] is True
    assert r["given_check_char"] == "50"
    assert r["expected_check_char"] == "50"
    assert r["decoded"] == {
        "country": "MT", "check_digits": "50", "business_code": "ZZZ",
        "business_default": True, "national_identifier": "670169305T",
        "shape_note": "8 digits + 1 check letter"}


def test_stdnum_spain_vector_valid():
    """python-stdnum at_02 published vector ES23ZZZ47690558N."""
    assert _check("47690558N", "ES") == 23
    r = digitkit.checkdigit(mode="check", value="ES23ZZZ47690558N",
                            scheme="sepa_ci")
    assert r["checksum_valid"] is True
    assert r["decoded"]["country"] == "ES"
    assert r["decoded"]["national_identifier"] == "47690558N"


def test_rust_crate_germany_vector_valid():
    """sepa.rs: DE00 wrong, correct is DE98."""
    assert _check("09999999999", "DE") == 98
    good = digitkit.checkdigit(mode="check", value="DE98ZZZ09999999999",
                               scheme="sepa_ci")
    assert good["checksum_valid"] is True
    bad = digitkit.checkdigit(mode="check", value="DE00ZZZ09999999999",
                              scheme="sepa_ci")
    assert bad["checksum_valid"] is False
    assert bad["expected_check_char"] == "98"


def test_epc_illustrative_examples_are_not_check_valid():
    """AT97ZZZ01234567890 and BE78ZZZ050D000000008 are the EPC's format
    illustrations; their check digits (97 / 78) are NOT the mod-97-10
    results. The tool says so, it does not silently accept a bad check."""
    r = digitkit.checkdigit(mode="check", value="AT97ZZZ01234567890",
                            scheme="sepa_ci")
    assert r["checksum_valid"] is False
    assert r["given_check_char"] == "97"
    # national 01234567890 + AT + 00 -> check 61, not 97
    assert r["expected_check_char"] == str(_check("01234567890", "AT")).zfill(2)
    r2 = digitkit.checkdigit(mode="check", value="BE78ZZZ050D000000008",
                             scheme="sepa_ci")
    assert r2["checksum_valid"] is False
    # BE has TWO structure forms; the Enterprise-number form 68 IS valid
    r3 = digitkit.checkdigit(mode="check", value="BE68ZZZ0123456789",
                             scheme="sepa_ci")
    assert r3["checksum_valid"] is True


def test_wrong_check_digit_names_expected():
    """A single corrupted check digit comes back with the expected pair."""
    r = digitkit.checkdigit(mode="check", value="MT59ZZZ670169305T",
                            scheme="sepa_ci")
    assert r["checksum_valid"] is False
    assert r["given_check_char"] == "59"
    assert r["expected_check_char"] == "50"


def test_business_code_excluded_from_arithmetic():
    """EPC262-08 §4: the check digit does not take the business code into
    account. Same national + country, any 3-char business code, SAME check."""
    a = digitkit.checkdigit(mode="check", value="MT50ZZZ670169305T",
                            scheme="sepa_ci")
    b = digitkit.checkdigit(mode="check", value="MT50ABC670169305T",
                            scheme="sepa_ci")
    assert a["expected_check_char"] == b["expected_check_char"] == "50"
    assert a["checksum_valid"] is True
    assert b["checksum_valid"] is True   # ABC is a legal business code


# ------------------------------------------------------------- generate
def test_generate_matches_epc_worked_example():
    g = digitkit.checkdigit(mode="generate", value="MTZZZ670169305T",
                            scheme="sepa_ci")
    assert g["check_char"] == "50"
    assert g["value"] == "MT50ZZZ670169305T"
    assert g["decoded"]["country"] == "MT"


def test_generate_roundtrip_validates():
    g = digitkit.checkdigit(mode="generate", value="ESZZZ47690558N",
                            scheme="sepa_ci")
    assert g["value"] == "ES23ZZZ47690558N"
    r = digitkit.checkdigit(mode="check", value=g["value"],
                            scheme="sepa_ci")
    assert r["checksum_valid"] is True


def test_generate_rejects_bad_shape():
    with pytest.raises(digitkit.DigitError) as e:
        digitkit.checkdigit(mode="generate", value="12345", scheme="sepa_ci")
    assert "country(2)" in str(e.value)


# --------------------------------------------------- auto / repair / scan
def test_autodetect_short_ci_without_scheme():
    """A short national part (PT, 6 digits) does not match the IBAN shape,
    so auto-detect reaches sepa_ci."""
    r = digitkit.checkdigit(mode="check", value="PT73ZZZ123456")
    assert r["detected"] is True
    assert "sepa_ci" in r["valid_candidates"]


def test_repair_finds_original_check_digits():
    """Corrupting one check digit of the MT example, repair must find the
    original MT50 back."""
    r = digitkit.checkdigit(mode="repair", value="MT59ZZZ670169305T",
                            scheme="sepa_ci")
    assert any(c["value"] == "MT50ZZZ670169305T" for c in r["candidates"])


def test_scan_finds_and_verifies_a_ci_token():
    r = digitkit.checkdigit(mode="scan",
                            text="mandate creditor MT50ZZZ670169305T ref42")
    hits = [x for x in r["found"] if any(
        c["scheme"] == "sepa_ci" for c in x["results"])]
    assert len(hits) == 1
    assert hits[0]["results"][0]["checksum_valid"] is True


# ------------------------------------------------------------- API + guard
def test_explicit_scheme_not_hijacked_by_iban_pointer():
    """A SEPA CI is IBAN-shaped; with scheme=sepa_ci the IBAN heuristic
    pointer must not fire — the explicit scheme wins."""
    body = {"mode": "check", "value": "MT50ZZZ670169305T",
            "scheme": "sepa_ci"}
    r = client.post("/api/v1/id/checkdigit", json=body)
    assert r.status_code == 200
    assert r.json()["checksum_valid"] is True
    assert "pointer" not in r.json()


def test_api_deterministic_sha256():
    body = {"mode": "generate", "value": "MTZZZ670169305T",
            "scheme": "sepa_ci"}
    r1 = client.post("/api/v1/id/checkdigit", json=body)
    r2 = client.post("/api/v1/id/checkdigit", json=body)
    assert r1.status_code == 200
    assert r1.json()["sha256"] == r2.json()["sha256"]
    assert r1.json()["value"] == "MT50ZZZ670169305T"


def test_scheme_list_closed_mentions_sepa_ci():
    with pytest.raises(digitkit.DigitError) as e:
        digitkit.checkdigit(mode="check", value="MT50ZZZ670169305T",
                            scheme="sepa_cii")
    assert "sepa_ci" in str(e.value)
