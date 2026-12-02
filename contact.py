"""Contact-request store for mechacut.studio — mirrors the moovicut-long
author-request store (lot 13) conventions, adapted to the FastAPI server:

  * append-only JSONL, one request per line, on the /data volume (Railway) —
    off the public git repo, never the author's personal email;
  * memory fallback when /data is absent (local dev, tests) — never crashes;
  * server alone judges the email (reuses checkers.check_email); the client
    only ever sends what it typed;
  * honeypot field swallowed silently; rate-limit + cap + named refusals;
  * inbox reads back unacknowledged rows and marks them read (for the
    Mac-side watcher that forwards new contacts by email and keeps the trace).

Nothing is ever written to any git repo. The file lives on the volume only."""

import json
import os
import threading
import time
from collections import deque
from pathlib import Path

MAX_MESSAGE = 4000
MAX_EMAIL = 254
MAX_WEBSITE = 300
DEFAULT_FILE = "/data/contact-requests.jsonl"

# per-IP rate limit window (memory only, mirror of the middleware philosophy)
_window_lock = threading.Lock()
_recent_calls = {}  # ip -> deque of timestamps (1 min window)
PER_MINUTE = 5
CAP = 50000


def contact_store_path(env=None):
    env = env if env is not None else os.environ
    return env.get("CONTACT_LOG_FILE") or DEFAULT_FILE


def _clamp(s, cap):
    s = "" if s is None else str(s)
    return s.replace("\r\n", "\n").replace("\r", "\n").strip()[:cap]


class ContactStore:
    def __init__(self, file_path=None, now=time.time):
        self.file_path = file_path or contact_store_path()
        self.now = now
        self._lock = threading.Lock()
        self._count = 0
        self._persistent = bool(self.file_path)
        if self._persistent:
            try:
                Path(self.file_path).parent.mkdir(parents=True, exist_ok=True)
            except Exception:
                self._persistent = False
            if self._persistent:
                try:
                    raw = Path(self.file_path).read_text(encoding="utf-8")
                    self._count = sum(1 for ln in raw.split("\n") if ln.strip())
                except FileNotFoundError:
                    self._count = 0
                except Exception:
                    # corrupt/odd state: quarantine and restart clean
                    try:
                        Path(self.file_path).rename(
                            "%s.corrupt-%d" % (self.file_path, int(self.now())))
                    except Exception:
                        pass
                    self._count = 0

    def _append(self, record):
        if not self._persistent:
            return
        try:
            with open(self.file_path, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(record, ensure_ascii=False) + "\n")
        except Exception:
            self._persistent = False

    def _all_rows(self):
        if not self._persistent:
            return []
        try:
            text = Path(self.file_path).read_text(encoding="utf-8")
        except Exception:
            return []
        rows = []
        for ln in text.split("\n"):
            if not ln.strip():
                continue
            try:
                rows.append(json.loads(ln))
            except Exception:
                rows.append({"_corrupt": True})
        return rows

    def add(self, email, message, website="", ip="", honeypot=""):
        # honeypot: a bot fills every field; swallow it silently (duplicate-like)
        if str(honeypot or "").strip():
            return {"ok": True, "duplicate": True}
        email = str(email or "").strip().lower()
        from checkers import check_email, CheckError
        try:
            check_email(email)
        except CheckError:
            return {"ok": False, "status": 400, "reason": "invalid_email"}
        if len(email) > MAX_EMAIL:
            return {"ok": False, "status": 400, "reason": "invalid_email"}
        message = _clamp(message, MAX_MESSAGE)
        if not message:
            return {"ok": False, "status": 400, "reason": "missing_message"}
        website = _clamp(website, MAX_WEBSITE)
        t = self.now()
        # rate limit (per-minute, in memory)
        with _window_lock:
            q = _recent_calls.setdefault(ip if ip else "anon", deque())
            while q and t - q[0] >= 60:
                q.popleft()
            if len(q) >= PER_MINUTE:
                return {"ok": False, "status": 429, "reason": "too_many_requests"}
            q.append(t)
        with self._lock:
            if self._count >= CAP:
                return {"ok": False, "status": 507, "reason": "request_log_full"}
            self._count += 1
            record = {
                "id": "%d-%d" % (int(t), self._count),
                "received_ms": int(t),
                "received_iso": time.strftime(
                    "%Y-%m-%dT%H:%M:%SZ", time.gmtime(t)),
                "email": email,
                "message": message,
                "website": website,
                "ack": False,
            }
            self._append(record)
        return {"ok": True, "duplicate": False, "id": record["id"]}

    def inbox(self, since=None):
        rows = self._all_rows()
        if since:
            out = []
            seen = False
            for r in rows:
                if r.get("_corrupt"):
                    continue
                if not seen:
                    if r.get("id") == since:
                        seen = True
                    continue
                if not r.get("ack"):
                    out.append(r)
            return out
        return [r for r in rows if not r.get("_corrupt") and not r.get("ack")]

    def acknowledge(self):
        """Mark every currently-unacknowledged row as read — atomic-ish rewrite."""
        if not self._persistent:
            return 0
        rows = self._all_rows()
        changed = 0
        for r in rows:
            if not r.get("_corrupt") and not r.get("ack"):
                r["ack"] = True
                changed += 1
        if changed:
            tmp = "%s.tmp-%d" % (self.file_path, int(self.now()))
            try:
                with open(tmp, "w", encoding="utf-8") as fh:
                    for r in rows:
                        fh.write(json.dumps(r, ensure_ascii=False) + "\n")
                os.replace(tmp, self.file_path)
            except Exception:
                try:
                    Path(tmp).unlink(missing_ok=True)
                except Exception:
                    pass
        return changed

    def total(self):
        return self._count


_store = None
_store_lock = threading.Lock()


def get_store():
    global _store
    with _store_lock:
        if _store is None:
            _store = ContactStore()
        return _store
