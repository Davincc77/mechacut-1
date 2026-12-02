"""Contact form + inbox — privacy from end to end.

The author's personal email must NEVER surface on any public page, and contact
requests must land off the public git repo (on the /data volume). These tests
pin that contract: named refusals, honeypot swallow, token-gated inbox, and no
email address in the rendered privacy/contact pages."""

import os
import pytest

from fastapi.testclient import TestClient
import main


@pytest.fixture()
def client(monkeypatch, tmp_path):
    monkeypatch.setenv("CONTACT_LOG_FILE", str(tmp_path / "contact.jsonl"))
    monkeypatch.setenv("CONTACT_ADMIN_TOKEN", "test-token")
    import contact
    contact._store = None
    return TestClient(main.app)


def test_contact_valid_roundtrip(client):
    r = client.post("/api/v1/contact",
                    json={"email": "a@example.com", "message": "hello",
                          "website": "", "hip": ""})
    assert r.status_code == 200
    b = r.json()
    assert b["ok"] is True and b["listed"] is True and b["duplicate"] is False
    assert "id" in b and b["id"]


def test_contact_invalid_email(client):
    r = client.post("/api/v1/contact",
                    json={"email": "not-an-email", "message": "x"})
    assert r.status_code == 400
    assert r.json()["error"] == "invalid_email"


def test_contact_missing_message(client):
    r = client.post("/api/v1/contact",
                    json={"email": "a@example.com", "message": "   "})
    assert r.status_code == 400
    assert r.json()["error"] == "missing_message"


def test_contact_honeypot_swallowed(client):
    # a bot fills the hidden 'website' field: swallowed quietly, nothing stored
    r = client.post("/api/v1/contact",
                    json={"email": "bot@example.com", "message": "spam",
                          "website": "http://spam", "hip": ""})
    assert r.status_code == 200
    assert r.json()["duplicate"] is True


def test_contact_extra_field_rejected(client):
    r = client.post("/api/v1/contact",
                    json={"email": "a@example.com", "message": "x",
                          "unexpected": 1})
    assert r.status_code == 400  # extra=forbid -> named refusal
    assert "Extra inputs are not permitted" in str(r.json())


def test_inbox_requires_token(client):
    r = client.get("/api/v1/contact/inbox")
    assert r.status_code == 401


def test_inbox_returns_and_acks(client):
    assert client.post("/api/v1/contact",
                       json={"email": "a@example.com", "message": "hi",
                             "website": "", "hip": ""}).status_code == 200
    r = client.get("/api/v1/contact/inbox",
                   headers={"x-contact-admin-token": "test-token"})
    assert r.status_code == 200
    assert r.json()["total_unacked"] == 1
    # ack then empty
    assert client.post("/api/v1/contact/ack",
                       headers={"x-contact-admin-token": "test-token"})
    r = client.get("/api/v1/contact/inbox",
                   headers={"x-contact-admin-token": "test-token"})
    assert r.json()["total_unacked"] == 0


def test_no_personal_email_on_public_pages(client):
    for path in ("/contact", "/privacy"):
        r = client.get(path)
        assert r.status_code == 200
        assert "enzoc1977" not in r.text
        assert "@gmail" not in r.text
