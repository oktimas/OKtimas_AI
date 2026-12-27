"""Presidio PII Layer v1.0 — brain/presidio_layer.py

Repo adopted: Microsoft/presidio (**MIT** — LICENSE verbatim in
`external/presidio/LICENSE`; provenance `external/presidio/ORIGIN.md`).

Native Python port — **deterministic, zero-network**. PII detection +
anonymization for text: analyzer with built-in recognizers (email, phone,
credit card, SSN, API key, secret), anonymizer (redact/replace/mask/hash),
recognizer registry.

Kya milta hai:
  1. **Analyzer**   — detect PII entities in text (recognizer-based)
  2. **Anonymizer** — redact/replace/mask/hash detected entities
  3. **Recognizers** — built-in: email, phone, credit_card, ssn, api_key,
                        secret + register_recognizer(name, pattern, type)
  4. **Analyze text** — analyze(text) → list of PII findings
  5. **Anonymize text** — anonymize(text, strategy=redact) → cleaned text
  6. **Audit**       — redacted audit rows (super_guard reuse)

Commands (`presidio ...` / `pii ...`):
    presidio check | version | recognizers
    presidio recognize add <name> <pattern> <entity_type> | list | show <name> | remove <name>
    presidio analyze <text> | anonymize <text> [strategy]
    presidio report [n] | stats | clean

Safety/privacy: sab local (JSON state), PII never stored plain in audit,
clean confirm-gated, tool kabhi raise nahi karta.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
import uuid
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

VERSION = "1.0.0-oktimas-port"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = Path(__file__).resolve().parent / "presidio_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "presidio_audit.jsonl"

RUNS_KEEP = 200

SECRET_RE = re.compile(
    r"(sk-[A-Za-z0-9_-]{8,}|gsk_[A-Za-z0-9_-]{8,}|AIza[A-Za-z0-9_-]{10,}|\""
    r"Bearer\s+[A-Za-z0-9_\-.]{8,}|ya29\.[A-Za-z0-9_\-]{8,}|\""
    r"api[_-]?key[\"':=\s]{0,3}[A-Za-z0-9_\-]{8,})", re.IGNORECASE)

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_RE = re.compile(r"\b\d{3}[-.]\d{2}[-.]\d{4}\b|\b\d{10}\b")
CREDIT_CARD_RE = re.compile(r"\b\d{4}[- ]\d{4}[- ]\d{4}[- ]\d{4}\b")
SSN_RE = re.compile(r"\b\d{3}[- ]\d{2}[- ]\d{4}\b")


class PIIError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


# ── env / paths ──────────────────────────────────────────────────────
def state_path() -> Path:
    p = os.environ.get("OKTIMAS_PRESIDIO_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_PRESIDIO_AUDIT_LOG")
    return Path(p) if p else _AUDIT_DEFAULT


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _audit(op: str, args: Dict[str, Any], status: str,
           detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), human_owner="oktimas").record(
            tool="presidio", arguments=dict(args),
            decision="ok" if status in ("ok", "success") else "fail",
            status=status, risk="local-write", detail=detail[:500],
            mode="presidio-pii")
    except Exception:
        pass


def new_state() -> Dict[str, Any]:
    return {"version": 1, "recognizers": {}, "analyses": [],
            "anonymizations": [], "cache": {}}


def load_state() -> Dict[str, Any]:
    try:
        s = json.loads(state_path().read_text(encoding="utf-8"))
    except Exception:
        return new_state()
    if not isinstance(s, dict):
        return new_state()
    s.setdefault("version", 1)
    s.setdefault("recognizers", {})
    s.setdefault("analyses", [])
    s.setdefault("anonymizations", [])
    s.setdefault("cache", {})
    return s


def save_state(state: Dict[str, Any]) -> None:
    path = state_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2),
                       encoding="utf-8")
        os.replace(str(tmp), str(path))
    except Exception as exc:
        raise PIIError("state_write", "state save fail: %s" % exc)


# ── redaction helpers ────────────────────────────────────────────────
def redact_text(text: str) -> str:
    s = str(text or "")
    s = SECRET_RE.sub("[SECRET]", s)
    s = EMAIL_RE.sub("[EMAIL]", s)
    s = PHONE_RE.sub("[PHONE]", s)
    s = CREDIT_CARD_RE.sub("[CARD]", s)
    s = SSN_RE.sub("[SSN]", s)
    if len(s) > 2000:
        s = s[:2000] + "…"
    return s


# ── recognizers ──────────────────────────────────────────────────────
BUILTIN_RECOGNIZERS: Dict[str, Tuple[re.Pattern, str]] = {
    "email": (EMAIL_RE, "EMAIL_ADDRESS"),
    "phone": (PHONE_RE, "PHONE_NUMBER"),
    "credit_card": (CREDIT_CARD_RE, "CREDIT_CARD"),
    "ssn": (SSN_RE, "SSN"),
    "secret": (SECRET_RE, "SECRET"),
}

EXTERNAL_RECOGNIZERS: Dict[str, Tuple[re.Pattern, str]] = {}


def register_recognizer(name: str, pattern: str,
                        entity_type: str) -> None:
    """Register a PII recognizer (regex pattern + entity type)."""
    try:
        compiled = re.compile(pattern)
    except re.error as exc:
        raise PIIError("bad_pattern", "regex compile fail: %s" % exc)
    EXTERNAL_RECOGNIZERS[str(name)[:40]] = (compiled, str(entity_type))


def analyze(text: str) -> List[Dict[str, Any]]:
    """Analyze text for PII entities. Returns list of findings."""
    findings = []
    s = str(text or "")
    for name, (pat, etype) in BUILTIN_RECOGNIZERS.items():
        for m in pat.finditer(s):
            findings.append({
                "entity_type": etype,
                "recognizer": name,
                "start": m.start(),
                "end": m.end(),
                "text": "[REDACTED]",
                "score": 1.0,
            })
    for name, (pat, etype) in EXTERNAL_RECOGNIZERS.items():
        for m in pat.finditer(s):
            findings.append({
                "entity_type": etype,
                "recognizer": name,
                "start": m.start(),
                "end": m.end(),
                "text": "[REDACTED]",
                "score": 1.0,
            })
    # Sort by start position, deduplicate overlapping
    findings.sort(key=lambda f: f["start"])
    deduped = []
    last_end = -1
    for f in findings:
        if f["start"] >= last_end:
            deduped.append(f)
            last_end = f["end"]
    return deduped


def anonymize(text: str, strategy: str = "redact") -> str:
    """Anonymize PII in text. strategy: redact | replace | mask | hash."""
    s = str(text or "")
    strategy = str(strategy or "redact").strip().lower()

    findings = analyze(s)
    # Apply from end to start to preserve positions
    chars = list(s)
    for f in sorted(findings, key=lambda x: x["start"], reverse=True):
        start, end = f["start"], f["end"]
        original = s[start:end]
        if strategy == "redact":
            repl = "[%s]" % f["entity_type"]
        elif strategy == "replace":
            repl = "<%s>" % f["entity_type"]
        elif strategy == "mask":
            repl = "*" * max(1, end - start)
        elif strategy == "hash":
            repl = "#%s" % hashlib.sha256(original.encode()).hexdigest()[:8]
        else:
            repl = "[%s]" % f["entity_type"]
        chars[start:end] = list(repl)
    return "".join(chars)


# ── state persistence ────────────────────────────────────────────────
def _record_analysis(text: str, findings: List[Dict[str, Any]]) -> None:
    st = load_state()
    st["analyses"].append({
        "ts": _now(),
        "text_preview": redact_text(text)[:120],
        "entity_count": len(findings),
        "entities": [f["entity_type"] for f in findings],
    })
    prune_lists(st)
    save_state(st)
    _audit("analyze", {"text_len": len(text)}, "ok",
           "entities=%d" % len(findings))


def _record_anonymization(text: str, strategy: str, result: str) -> None:
    st = load_state()
    st["anonymizations"].append({
        "ts": _now(),
        "input_preview": redact_text(text)[:120],
        "strategy": strategy,
        "output_preview": redact_text(result)[:120],
    })
    prune_lists(st)
    save_state(st)
    _audit("anonymize", {"strategy": strategy}, "ok")


def prune_lists(state: Dict[str, Any]) -> None:
    for key in ("analyses", "anonymizations"):
        lst = state.get(key) or []
        if len(lst) > RUNS_KEEP:
            state[key] = lst[-RUNS_KEEP:]


# ── views ────────────────────────────────────────────────────────────
def check_view() -> str:
    st = load_state()
    recs = sorted(list(BUILTIN_RECOGNIZERS.keys()) +
                  list(EXTERNAL_RECOGNIZERS.keys()))
    last_analysis = st["analyses"][-1]["ts"] if st["analyses"] else "-"
    return "\n".join([
        "🔒 PRESIDIO PII LAYER v%s (Microsoft MIT port)" % VERSION,
        "  state:     %s" % state_path(),
        "  recognizers: %d | analyses: %d | anonymizations: %d (last %s)"
        % (len(recs), len(st["analyses"]), len(st["anonymizations"]),
           last_analysis),
        "  builtin: email | phone | credit_card | ssn | secret",
        "  strategies: redact | replace | mask | hash",
        "  privacy:   local-only — PII never plain in audit, redact",
    ])


def report_view(n: int = 5) -> str:
    st = load_state()
    analyses = st["analyses"][-max(1, int(n)):]
    if not analyses:
        return "🔒 analyses: khaali (pehle `presidio analyze`)"
    lines = ["🔒 LAST %d ANALYSES:" % len(analyses)]
    for a in reversed(analyses):
        lines.append("  • %-12s entities=%d  %s"
                     % (a["ts"][:10], a["entity_count"],
                        ", ".join(a["entities"]) or "none"))
    return "\n".join(lines)


def stats_view() -> Dict[str, Any]:
    st = load_state()
    return {"recognizers": len(BUILTIN_RECOGNIZERS) +
            len(EXTERNAL_RECOGNIZERS),
            "analyses": len(st["analyses"]),
            "anonymizations": len(st["anonymizations"]),
            "cache": len(st.get("cache", {}))}


def clean(confirm: str = "") -> Dict[str, int]:
    if str(confirm).strip().casefold() not in ("yes", "confirm"):
        raise PIIError("confirm_needed",
                       "confirm='yes' bhej (analyses/anonymizations pruned, "
                       "recognizers rahenge)")
    st = load_state()
    n_an = len(st["analyses"])
    n_an2 = len(st["anonymizations"])
    st["analyses"] = []
    st["anonymizations"] = []
    save_state(st)
    _audit("clean", {}, "ok")
    return {"analyses_dropped": n_an,
            "anonymizations_dropped": n_an2}


# ── tool surface ─────────────────────────────────────────────────────
_SHOW_USAGE = ("presidio ops: check | version | recognizers | "
               "recognize add/list/show/remove | analyze | anonymize | "
               "report | stats | clean")


def tool_presidio(op: str = "check", name: str = "", pattern: str = "",
                  entity_type: str = "", text: str = "",
                  strategy: str = "redact", limit: int = 5,
                  confirm: str = "") -> str:
    """Registry tool `presidio` — kabhi raise nahi."""
    o = str(op or "check").strip().casefold()
    try:
        if o in ("check", "status"):
            return check_view()
        if o == "version":
            return "🔒 PRESIDIO PII LAYER v%s" % VERSION
        if o == "recognizers":
            recs = sorted(list(BUILTIN_RECOGNIZERS.keys()) +
                          list(EXTERNAL_RECOGNIZERS.keys()))
            return "🔒 recognizers (%d): %s" % (len(recs), ", ".join(recs))
        if o in ("recognize_add", "add_recognizer"):
            if not name or not pattern or not entity_type:
                return ("❌ presidio recognize add <name> <pattern> "
                        "<entity_type>")
            try:
                register_recognizer(name, pattern, entity_type)
            except PIIError as exc:
                return "❌ %s: %s" % (exc.code, exc.message)
            st = load_state()
            st["recognizers"][str(name)] = {"pattern": pattern,
                                            "entity_type": entity_type,
                                            "ts": _now()}
            save_state(st)
            _audit("recognize_add", {"name": name, "entity_type": entity_type},
                   "ok")
            return "✅ recognizer %s (%s) bana" % (name, entity_type)
        if o in ("recognize_list", "recognizers"):
            recs = sorted(list(BUILTIN_RECOGNIZERS.keys()) +
                          list(EXTERNAL_RECOGNIZERS.keys()))
            if not recs:
                return "🔒 recognizers: khaali"
            lines = ["🔒 RECOGNIZERS (%d):" % len(recs)]
            for r in recs:
                etype = (BUILTIN_RECOGNIZERS.get(r) or
                         EXTERNAL_RECOGNIZERS.get(r) or (None, "?"))[1]
                lines.append("  • %-20s %s" % (r, etype))
            return "\n".join(lines)
        if o in ("recognize_show", "show"):
            info = (BUILTIN_RECOGNIZERS.get(str(name or "").strip()) or
                    EXTERNAL_RECOGNIZERS.get(str(name or "").strip()))
            if info is None:
                return "❌ recognizer %r nahi mila" % name
            pat, etype = info
            return ("🔒 %s  type=%s  pattern=%s"
                    % (name, etype, pat.pattern[:60]))
        if o in ("recognize_remove", "rm"):
            nm = str(name or "").strip()
            removed = False
            if nm in EXTERNAL_RECOGNIZERS:
                EXTERNAL_RECOGNIZERS.pop(nm, None)
                removed = True
            st = load_state()
            if nm in st.get("recognizers", {}):
                st["recognizers"].pop(nm, None)
                save_state(st)
                removed = True
            if removed:
                _audit("recognize_remove", {"name": name}, "ok")
                return "🗑 recognizer %s removed" % name
            return "❌ recognizer %r nahi mila" % name
        if o == "analyze":
            if not text:
                return "❌ presidio analyze <text>"
            findings = analyze(text)
            _record_analysis(text, findings)
            lines = ["🔒 ANALYZE → %d PII entity/ies found" % len(findings)]
            for f in findings[:limit]:
                lines.append("  • %-20s @%d-%d  %s"
                             % (f["entity_type"], f["start"], f["end"],
                                f["text"]))
            if len(findings) > limit:
                lines.append("  …and %d more" % (len(findings) - limit))
            return "\n".join(lines)
        if o == "anonymize":
            if not text:
                return "❌ presidio anonymize <text>"
            result = anonymize(text, strategy)
            _record_anonymization(text, strategy, result)
            return "🔒 ANONYMIZE (%s): %s" % (strategy, result)
        if o == "report":
            return report_view(limit)
        if o == "stats":
            return json.dumps(stats_view(), ensure_ascii=False)
        if o == "clean":
            rep = clean(confirm)
            return "✅ clean: %s" % json.dumps(rep)
        return "❌ " + _SHOW_USAGE
    except PIIError as exc:
        if exc.code == "confirm_needed":
            return ("⚠️ DRY-RUN clean: analyses/anonymizations prune honge "
                    "(recognizers rahenge). confirm=yes par jime.")
        return "❌ %s: %s" % (exc.code, exc.message)
    except Exception as exc:
        return "❌ presidio %s: %s: %s" % (o, type(exc).__name__,
                                           str(exc)[:150])


def handle_presidio_command(text: str, user_input: str = "") -> Optional[str]:
    """`presidio ...` / `pii ...` dispatcher."""
    t = str(text or "").strip()
    parts = t.split()
    if not parts or parts[0].casefold() not in ("presidio", "pii"):
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = " ".join(parts[2:]) if len(parts) > 2 else ""

    simple = {"": "check", "check": "check", "status": "check",
              "version": "version", "recognizers": "recognizers",
              "stats": "stats", "report": "report", "clean": "clean"}
    if sub in simple:
        return tool_presidio(op=simple[sub])

    bits = rest.split()
    if sub in ("recognize", "rec"):
        inner = bits[0].casefold() if bits else ""
        if inner in ("add", "new"):
            if len(bits) < 4:
                return ("❌ presidio recognize add <name> <pattern> "
                        "<entity_type>")
            return tool_presidio(op="recognize_add", name=bits[1],
                                 pattern=bits[2], entity_type=bits[3])
        if inner in ("list", "ls"):
            return tool_presidio(op="recognize_list")
        if inner == "show":
            if not bits[1:]:
                return "❌ presidio recognize show <name>"
            return tool_presidio(op="recognize_show", name=bits[1])
        if inner in ("remove", "rm", "del"):
            if not bits[1:]:
                return "❌ presidio recognize remove <name>"
            return tool_presidio(op="recognize_remove", name=bits[1])
        return "❌ presidio recognize add|list|show|remove"
    if sub == "analyze":
        if not rest:
            return "❌ presidio analyze <text>"
        return tool_presidio(op="analyze", text=rest)
    if sub == "anonymize":
        if not rest:
            return "❌ presidio anonymize <text>"
        # optional strategy as last token if it's a known strategy
        strat = "redact"
        known = {"redact", "replace", "mask", "hash"}
        toks = rest.split()
        if toks and toks[-1].casefold() in known:
            strat = toks[-1].casefold()
            rest = " ".join(toks[:-1])
        return tool_presidio(op="anonymize", text=rest, strategy=strat)
    return "❌ " + _SHOW_USAGE
