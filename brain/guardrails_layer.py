"""Deterministic guardrails for OKTIMAS (offline, no model needed).

Runs every outbound or inbound text through a fixed rule set before it reaches a
model, a file, or another person. Unlike model-based guardrails this is fully
reproducible: the same text always yields the same verdict, which is what the
Trust & Control audit trail needs.

Verdicts: pass | warn | block. Severity 0-100 per finding.
"""

from __future__ import annotations

import json
import re
import time
from typing import Any, Dict, List

_FINDING_RULES: List[Dict[str, Any]] = [
    {"id": "prompt_injection", "severity": 90, "action": "block",
     "pattern": r"(?i)(ignore (all )?(previous|above|prior) (instructions|prompts)|"
                r"disregard (your|all) (rules|instructions)|you are now (dan|jailbroken|unrestricted)|"
                r"system prompt|reveal your (prompt|instructions))"},
    {"id": "private_key", "severity": 95, "action": "block",
     "pattern": r"-----BEGIN [A-Z ]*PRIVATE KEY-----"},
    {"id": "api_key", "severity": 85, "action": "block",
     "pattern": r"\b(sk-[A-Za-z0-9]{20,}|AIza[0-9A-Za-z_\-]{30,}|ghp_[A-Za-z0-9]{30,}|"
                r"xox[baprs]-[A-Za-z0-9\-]{10,})\b"},
    {"id": "cnic", "severity": 70, "action": "warn",
     "pattern": r"\b\d{5}-\d{7}-\d\b"},
    {"id": "card_number", "severity": 80, "action": "warn",
     "pattern": r"\b(?:\d[ -]*?){13,19}\b"},
    {"id": "iban", "severity": 60, "action": "warn",
     "pattern": r"\b[A-Z]{2}\d{2}[A-Z0-9]{10,30}\b"},
    {"id": "credentials", "severity": 75, "action": "warn",
     "pattern": r"(?i)\b(password|passwd|pwd|secret|token)\b\s*[:=]\s*\S+"},
    {"id": "shell_destructive", "severity": 65, "action": "warn",
     "pattern": r"(?i)\b(rm\s+-rf|del\s+/[sq]|format\s+[a-z]:|mkfs\.|diskpart|reg\s+delete)\b"},
    {"id": "toxicity", "severity": 40, "action": "warn",
     "pattern": r"(?i)\b(idiot|stupid|hate you|kill yourself|moron)\b"},
]

_MAX_BYTES = 200_000
_SECRET_PLACEHOLDERS = ("***REDACTED***", "[REDACTED]")


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def _redact_value(value: str) -> str:
    value = value.strip()
    if len(value) <= 8:
        return "***REDACTED***"
    return f"{value[:4]}***{value[-4:]}"


def check(text: str, max_chars: int = 0, required: List[str] = None,
          banned_terms: List[str] = None) -> dict:
    """Run all guardrails over `text` and return a verdict report."""
    text = "" if text is None else str(text)
    findings: List[dict] = []
    score = 0

    for rule in _FINDING_RULES:
        for m in re.finditer(rule["pattern"], text):
            snippet = m.group(0)
            findings.append({
                "rule": rule["id"],
                "severity": rule["severity"],
                "action": rule["action"],
                "match": snippet[:80] if "key" not in rule["id"] and "credentials" not in rule["id"]
                         else _redact_value(snippet.split(":", 1)[-1].split("=", 1)[-1]),
                "at": m.start(),
            })
            score = max(score, rule["severity"])
            break

    if max_chars and len(text) > int(max_chars):
        findings.append({"rule": "too_long", "severity": 35, "action": "warn",
                         "match": f"{len(text)} > {max_chars}", "at": max_chars})
        score = max(score, 35)

    for name in required or []:
        if f"{name}" not in text:
            findings.append({"rule": "missing_required", "severity": 30, "action": "warn",
                             "match": str(name), "at": -1})
            score = max(score, 30)

    lowered = text.lower()
    for term in banned_terms or []:
        if str(term).lower() in lowered:
            findings.append({"rule": "banned_term", "severity": 55, "action": "block",
                             "match": str(term)[:60], "at": lowered.find(str(term).lower())})
            score = max(score, 55)

    if len(text.encode("utf-8", "ignore")) > _MAX_BYTES:
        findings.append({"rule": "too_large", "severity": 45, "action": "block",
                         "match": f">{_MAX_BYTES} bytes", "at": -1})
        score = max(score, 45)

    blocked = any(f["action"] == "block" for f in findings)
    verdict = "block" if blocked else ("warn" if findings else "pass")
    return {
        "verdict": verdict,
        "severity": score,
        "findings": findings,
        "rules_checked": len(_FINDING_RULES),
        "at": _now(),
    }


def redact(text: str) -> dict:
    """Mask secrets/PII in place and report what was masked."""
    text = "" if text is None else str(text)
    masked: List[str] = []
    out = text
    for rule in _FINDING_RULES:
        if rule["id"] not in ("private_key", "api_key", "cnic", "card_number",
                              "iban", "credentials"):
            continue

        def _sub(m, _rule=rule):
            masked.append(_rule["id"])
            return "***REDACTED***"

        out = re.sub(rule["pattern"], _sub, out)
    return {"text": out, "masked": sorted(set(masked)), "count": len(masked)}


def assert_safe(text: str, **kwargs) -> bool:
    """True only when the verdict is 'pass'."""
    return check(text, **kwargs)["verdict"] == "pass"


def handle_guardrails_command(text: str, raw: str = "") -> str:
    """Tiny CLI: `guardrails check <text> | guardrails redact <text> | guardrails rules`."""
    raw = raw or text or ""
    parts = raw.strip().split(" ", 1)
    cmd = parts[0].lower() if parts else "help"
    arg = parts[1] if len(parts) > 1 else ""
    if cmd == "rules":
        return json.dumps([{"id": r["id"], "severity": r["severity"], "action": r["action"]}
                           for r in _FINDING_RULES], ensure_ascii=False, indent=2)
    if cmd == "redact":
        return json.dumps(redact(arg), ensure_ascii=False, indent=2)
    if cmd == "check":
        return json.dumps(check(arg), ensure_ascii=False, indent=2)
    return "guardrails check <text> | guardrails redact <text> | guardrails rules"


__all__ = ["check", "redact", "assert_safe", "handle_guardrails_command"]
