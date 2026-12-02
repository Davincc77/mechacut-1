"""Bundle 164 — /check/partial: silent-partial detector.

Golds traced by hand (not copied from the module). The claim: a well-formed
tool result can silently drop fields the caller's contract expects; the
model accepts the partial as the whole and fabricates on the gap
(arXiv 2611.28341). This gate replaces blind trust with a closed verdict.

Oracle: the expected present/missing sets are derived by walking each
dotted path BY HAND on the literal input objects below — never from the
implementation.
"""
import json
import pytest
from fastapi.testclient import TestClient

import main as m

client = TestClient(m.app)


def _post(url, body):
    r = client.post(url, json=body)
    return r.status_code, r.json()


# ------------------------------------------------------- module-level golds
def test_complete_all_paths_present():
    from partialkit import check_partial
    data = {"name": "ada", "meta": {"source": "tools/list",
                                    "count": 42}, "items": [1, 2]}
    out = check_partial(data, ["name", "meta.source", "meta.count"])
    assert out["verdict"] == "COMPLETE"
    assert out["missing"] == []
    assert out["present"] == ["name", "meta.source", "meta.count"]
    assert out["extra"] == ["items"]


def test_partial_one_nested_key_dropped():
    from partialkit import check_partial
    data = {"name": "ada", "meta": {"source": "tools/list"}}
    out = check_partial(data, ["name", "meta.source", "meta.count"])
    assert out["verdict"] == "PARTIAL"
    assert out["present"] == ["name", "meta.source"]
    assert out["missing"] == ["meta.count"]
    assert out["extra"] == []


def test_empty_object():
    from partialkit import check_partial
    out = check_partial({}, ["a", "b"])
    assert out["verdict"] == "EMPTY"
    assert out["present"] == []
    assert out["missing"] == ["a", "b"]
    assert out["extra"] == []


def test_null_value_is_present_key():
    from partialkit import check_partial
    # a key whose value is None is PRESENT — the key exists.
    out = check_partial({"a": None, "b": 1}, ["a", "b"])
    assert out["verdict"] == "COMPLETE"
    assert out["present"] == ["a", "b"]


def test_mid_walk_list_stops_resolution():
    from partialkit import check_partial
    # a path that walks THROUGH a list cannot be resolved — absent.
    data = {"items": [{"id": 7}]}
    out = check_partial(data, ["items.id"])
    assert out["verdict"] == "PARTIAL"
    assert out["missing"] == ["items.id"]


def test_refusal_data_not_object():
    from partialkit import check_partial, PartialError
    import pytest
    with pytest.raises(PartialError):
        check_partial([1, 2], ["a"])


def test_refusal_empty_expect():
    from partialkit import check_partial, PartialError
    import pytest
    with pytest.raises(PartialError):
        check_partial({"a": 1}, [])


# --------------------------------------------------------- HTTP golds (wired)
def test_http_complete():
    code, body = _post(
        "/api/v1/check/partial",
        {"data": {"name": "x", "meta": {"source": "s", "count": 3}},
         "expect": ["name", "meta.source", "meta.count"]})
    assert code == 200
    assert body["verdict"] == "COMPLETE"
    assert "sha256" in body


def test_http_partial_names_the_gap():
    code, body = _post(
        "/api/v1/check/partial",
        {"data": {"name": "x", "meta": {"source": "s"}},
         "expect": ["name", "meta.source", "meta.count"]})
    assert code == 200
    assert body["verdict"] == "PARTIAL"
    assert body["missing"] == ["meta.count"]


def test_http_400_names_field():
    code, body = _post(
        "/api/v1/check/partial",
        {"data": [1, 2], "expect": ["a"]})
    assert code == 400
    assert body["error"] == "invalid_input"


def test_determinism_same_bytes():
    payload = {"data": {"a": 1, "b": {"c": 2}},
               "expect": ["a", "b.c", "b.d"]}
    _, b1 = _post("/api/v1/check/partial", payload)
    _, b2 = _post("/api/v1/check/partial", payload)
    assert b1["sha256"] == b2["sha256"]
    assert b1 == b2


# --------------------------------------------- routeur FR/PT (b164-lecon)
# La phrase NUE que l'utilisateur tape réellement — « résultat partiel » /
# « resultado parcial » — doit router check_partial TOP1. Avant le fix, le
# mot « partiel » (3 pts) seul restait SOUS le plancher 4, « résultat » ne
# portait pas la surface FR dans le hay (leçon b115 : le stemmeur est
# superficiel, le hay porte les FORMES DE SURFACE, jamais une hypothèse de
# racine). Attendu calculé à la main : resultat(3)+partiel(3)=6 et
# resultado(3)+parcial(3)=6, au-dessus du plancher.
def test_route_bare_french_partiel():
    r = client.get("/route", params={"q": "résultat partiel"})
    tools = r.json()["tools"]
    assert tools and tools[0]["tool"] == "check_partial"


def test_route_bare_portuguese_parcial():
    r = client.get("/route", params={"q": "resultado parcial"})
    tools = r.json()["tools"]
    assert tools and tools[0]["tool"] == "check_partial"


def test_route_french_incomplet():
    r = client.get("/route", params={"q": "résultat incomplet"})
    tools = r.json()["tools"]
    assert tools and tools[0]["tool"] == "check_partial"
