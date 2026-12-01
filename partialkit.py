"""Bundle 164 — silent-partial detector for weak agents.

A tool call that returns a *well-formed* object can still be silently
incomplete: the server dropped a field the caller's contract expects, and
the model accepts the partial object as the whole answer, then fabricates
on the gap (arXiv 2611.28341: partial data drives up to 38% of confident
fabrications; ToolUniverse 2609.26836: "missing qualifier treated as
absence"). This module turns that blind trust into a measurement: the
caller declares the paths it expects, and the gate reports which are
present, which are silently missing, and a closed verdict COMPLETE |
PARTIAL | EMPTY.

Closed grammar, exact verdicts, deterministic order. No LLM, no network,
no state. Same request -> same bytes.
"""
import hashlib
import json

__all__ = ["PartialError", "check_partial"]


class PartialError(Exception):
    """Closed-vocabulary refusal: message names the expected shape."""


def _resolve_path(obj, path):
    """Walk a dotted path through nested objects. Returns (present, value).

    A path segment that hits a non-dict container mid-walk (list, scalar)
    stops the walk: the leaf is treated as ABSENT, never guessed — the
    caller must declare the exact shape. A present key whose value is None
    still counts PRESENT (the key is there); absence is about the KEY,
    not the truthiness of its value.
    """
    if not isinstance(path, str) or not path.strip():
        raise PartialError("each expected path must be a non-empty string")
    segs = path.split(".")
    cur = obj
    for seg in segs:
        if not isinstance(cur, dict) or seg not in cur:
            return False, None
        cur = cur[seg]
    return True, cur


def _top_key(path):
    return path.split(".")[0].strip()


def check_partial(data, expect):
    if not isinstance(data, dict):
        raise PartialError("data must be a JSON object (dict)")
    if not isinstance(expect, list) or not expect:
        raise PartialError("expect must be a non-empty array of dotted "
                           "path strings")
    seen = set()
    cleaned = []
    for p in expect:
        if not isinstance(p, str) or not p.strip():
            raise PartialError("each expected path must be a non-empty "
                               "string")
        if p in seen:
            continue
        seen.add(p)
        cleaned.append(p)

    present = []
    missing = []
    for p in cleaned:
        ok, _val = _resolve_path(data, p)
        (present if ok else missing).append(p)

    # extra = top-level keys carried by data but referenced by no expected
    # path.
    expected_tops = {_top_key(p) for p in cleaned}
    extra = sorted(k for k in data if k not in expected_tops)

    if not data:
        verdict = "EMPTY"
    elif missing:
        verdict = "PARTIAL"
    else:
        verdict = "COMPLETE"

    out = {
        "verdict": verdict,
        "expected": len(cleaned),
        "present": present,
        "missing": missing,
        "extra": extra,
    }
    out["sha256"] = hashlib.sha256(
        json.dumps(out, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    return out
