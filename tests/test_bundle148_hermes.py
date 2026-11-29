# -*- coding: utf-8 -*-
"""Bundle 148 — money_split_basket.

Split a FINAL CHARGED total across declared item baskets by their named
sub-totals. The real discount/tax delta is NAMED (sum(subs)-total), never
guessed; allocation is proportional to each basket's subtotal, cent-exact,
remainder closed (floor + leftover cents to first baskets by fractional
part desc, ties by order). Golds lifted verbatim from
docs/proposals/money_split_basket.json (door sha a96084d7…).
"""
from fastapi.testclient import TestClient
import main

client = TestClient(main.app)
URL = "/api/v1/money/split-basket"


def _post(body):
    r = client.post(URL, json=body)
    return r.status_code, r.json()


def test_split_final_total_over_declared_baskets():
    # 527 declared, 454 charged -> real discount 73.00, named, allocated
    # proportionally: A 200.00, B 327.00 -> 172.30 / 281.70 (sums back 454.00).
    s, b = _post({
        "total_charged": "454.00",
        "baskets": [{"id": "A", "subtotal": "200.00"},
                    {"id": "B", "subtotal": "327.00"}],
    })
    assert s == 200
    assert b["shares"] == [{"id": "A", "pay": "172.30"},
                           {"id": "B", "pay": "281.70"}]
    assert b["remainder"] == "0.00"
    assert b["allocation_base_named"] == "subtotal"
    assert b["discount_real"] == "73.00"
    assert b["total"] == "454.00"
    assert "sha256" in b


def test_no_discount_passes_through_unchanged():
    s, b = _post({
        "total_charged": "100.00",
        "baskets": [{"id": "A", "subtotal": "60.00"},
                    {"id": "B", "subtotal": "40.00"}],
    })
    assert s == 200
    assert b["shares"] == [{"id": "A", "pay": "60.00"},
                           {"id": "B", "pay": "40.00"}]
    assert b["remainder"] == "0.00"
    assert b["discount_real"] == "0.00"


def test_leftover_cent_is_deterministic_by_order():
    # Equal subtotals, odd charged total: the extra cent is a function of
    # order, never hashing luck.
    s, b = _post({
        "total_charged": "99.99",
        "baskets": [{"id": "A", "subtotal": "100.00"},
                    {"id": "B", "subtotal": "100.00"}],
    })
    assert s == 200
    assert b["shares"] == [{"id": "A", "pay": "50.00"},
                           {"id": "B", "pay": "49.99"}]
    assert b["remainder"] == "0.00"


def test_extra_input_is_refused_by_name():
    s, b = _post({
        "total_charged": "50.00",
        "baskets": [{"id": "A", "subtotal": "50.00"}],
        "unknown_field": "x",
    })
    assert s == 400
    assert b["error"] == "invalid_input"
    assert "unknown_field" in str(b)
