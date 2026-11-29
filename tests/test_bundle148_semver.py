# -*- coding: utf-8 -*-
"""Bundle 148 — semver_satisfies.

Does a version satisfy a range? semver.org 2.0.0 ranges + node-semver
operators: caret/tilde, comparators, unions (||), x-ranges, prerelease
excluded unless named. Golds lifted verbatim from
docs/proposals/semver_satisfies.json (artifact scout sha 23939559).
"""
from fastapi.testclient import TestClient
import main

client = TestClient(main.app)
URL = "/api/v1/semver/satisfies"


def _post(body):
    r = client.post(URL, json=body)
    return r.status_code, r.json()


def test_caret_satisfied():
    s, b = _post({"version": "1.2.3", "range": "^1.2.3"})
    assert s == 200 and b["satisfies"] is True


def test_caret_major_bump_fails():
    s, b = _post({"version": "2.0.0", "range": "^1.2.3"})
    assert s == 200 and b["satisfies"] is False


def test_tilde_minor_bump_fails():
    s, b = _post({"version": "1.9.0", "range": "~1.8.5"})
    assert s == 200 and b["satisfies"] is False


def test_tilde_patch_satisfied():
    s, b = _post({"version": "1.8.9", "range": "~1.8.5"})
    assert s == 200 and b["satisfies"] is True


def test_comparator_chain_satisfied():
    s, b = _post({"version": "1.2.3", "range": ">=1.0.0 <2.0.0"})
    assert s == 200 and b["satisfies"] is True


def test_union_satisfied_by_left():
    s, b = _post({"version": "1.2.3", "range": ">=1.0.0 <2.0.0 || ^3.0.0"})
    assert s == 200 and b["satisfies"] is True


def test_prerelease_excluded_unless_named():
    s, b = _post({"version": "1.2.3-beta.1", "range": "^1.2.3"})
    assert s == 200 and b["satisfies"] is False


def test_xrange_satisfied():
    s, b = _post({"version": "1.2.3", "range": "1.2.x"})
    assert s == 200 and b["satisfies"] is True


def test_invalid_version_refused():
    s, b = _post({"version": "not.a.version", "range": "^1.2.3"})
    assert s == 400
    assert b["error"] == "invalid_input"
    assert "version" in str(b)


def test_extra_input_refused():
    s, b = _post({"version": "1.2.3", "range": "^1.0.0", "boom": 1})
    assert s == 400
    assert b["error"] == "invalid_input"
