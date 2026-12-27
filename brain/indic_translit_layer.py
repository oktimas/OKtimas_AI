# -*- coding: utf-8 -*-
r"""Indic Transliteration Layer — native stdlib port of 2 repos.

Upstreams (verbatim LICENSE + ORIGIN in ``external/indic_translit/``):
  * AI4Bharat/IndicXlit                    — MIT
  * indic-transliteration/indic_transliteration_py — MIT

Reconstruction 2026-11-30, repos #48/#49 of Hassan's 87-repo list.
Ported pattern: script-aware transliteration through a phonetic Latin
intermediate — Devanagari / Bengali / Tamil / Telugu / Urdu(Arabic) to
IAST-like romanization and back, with cross-script mapping, batch mode,
reversible user rules, and append-only redacted audit.

No AI4Bharat model weights, no network, no heavy dependency. Never raises.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
import time
import unicodedata
from typing import Any

_VERSION = "1.0.0"
_UPSTREAMS = ("AI4Bharat/IndicXlit", "indic-transliteration/indic_transliteration_py")
_LICENSE = "MIT"

_BASE = os.environ.get(
    "OKTIMAS_TRANSLIT_DIR",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"),
)
_RULES = os.path.join(_BASE, "indic_translit_rules.json")
_AUDIT = os.path.join(_BASE, "indic_translit_audit.jsonl")

_SECRET_RE = re.compile(
    r"(sk-[A-Za-z0-9_\-]{8,}|ghp_[A-Za-z0-9]{8,}|AKIA[A-Z0-9]{8,}"
    r"|Bearer\s+[A-Za-z0-9._\-]{8,}"
    r"|(?:api[_-]?key|token|secret)=[A-Za-z0-9._\-]{8,})",
    re.IGNORECASE,
)
_URL_RE = re.compile(r"^(https?|ftp|file|ws|wss)://", re.IGNORECASE)

# Phonetic Latin seeds. Each map is codepoint -> IAST-like token. Reverse
# maps are derived deterministically (longest token first).
_DEVANAGARI = {
    "अ": "a", "आ": "aa", "इ": "i", "ई": "ii", "उ": "u", "ऊ": "uu",
    "ए": "e", "ऐ": "ai", "ओ": "o", "औ": "au",
    "क": "ka", "ख": "kha", "ग": "ga", "घ": "gha", "ङ": "nga",
    "च": "ca", "छ": "cha", "ज": "ja", "झ": "jha", "ञ": "nya",
    "ट": "ta", "ठ": "tha", "ड": "da", "ढ": "dha", "ण": "na",
    "त": "ta", "थ": "tha", "द": "da", "ध": "dha", "न": "na",
    "प": "pa", "फ": "pha", "ब": "ba", "भ": "bha", "म": "ma",
    "य": "ya", "र": "ra", "ल": "la", "व": "va",
    "श": "sha", "ष": "ssa", "स": "sa", "ह": "ha",
    "क्ष": "ksha", "त्र": "tra", "ज्ञ": "jnya",
    "ा": "aa", "ि": "i", "ी": "ii", "ु": "u", "ू": "uu",
    "े": "e", "ै": "ai", "ो": "o", "ौ": "au", "्": "",
    "ं": "n", "ः": "h", "ँ": "n", "।": ".", "?": "?",
}
_BENGALI = {
    "অ": "a", "আ": "aa", "ই": "i", "ঈ": "ii", "উ": "u", "ঊ": "uu",
    "এ": "e", "ঐ": "ai", "ও": "o", "ঔ": "au",
    "ক": "ka", "খ": "kha", "গ": "ga", "ঘ": "gha", "ঙ্গ": "nga",
    "চ": "ca", "ছ": "cha", "জ": "ja", "ঝ": "jha", "ঞ": "nya",
    "ট": "ta", "ঠ": "tha", "ড": "da", "ঢ": "dha", "ণ": "na",
    "ত": "ta", "থ": "tha", "দ": "da", "ধ": "dha", "ন": "na",
    "প": "pa", "ফ": "pha", "ব": "ba", "ভ": "bha", "ম": "ma",
    "য": "ya", "র": "ra", "ল": "la", "ব": "va",
    "শ": "sha", "ষ": "ssa", "স": "sa", "হ": "ha",
    "া": "aa", "ি": "i", "ী": "ii", "ু": "u", "ূ": "uu",
    "ে": "e", "ৈ": "ai", "ো": "o", "ৌ": "au", "্": "",
    "ং": "n", "ঃ": "h", "।": ".",
}
_TAMIL = {
    "அ": "a", "ஆ": "aa", "இ": "i", "ஈ": "ii", "உ": "u", "ஊ": "uu",
    "எ": "e", "ஏ": "ee", "ஐ": "ai", "ஒ": "o", "ஓ": "oo", "ஔ": "au",
    "க": "ka", "ங": "nga", "ச": "ca", "ஞ": "nya", "ட": "ta",
    "ண": "na", "த": "tha", "ந": "na", "ன": "na", "ப": "pa",
    "ம": "ma", "ய": "ya", "ர": "ra", "ல": "la", "வ": "va",
    "ழ": "zha", "ள": "lla", "ற": "rra", "ந": "na", "ஹ": "ha",
    "ா": "aa", "ி": "i", "ீ": "ii", "ு": "u", "ூ": "uu",
    "ே": "ee", "ை": "ai", "ோ": "oo", "ௌ": "au", "்": "",
}
_TELUGU = {
    "అ": "a", "ఆ": "aa", "ఇ": "i", "ఈ": "ii", "ఉ": "u", "ఊ": "uu",
    "ఎ": "e", "ఏ": "ee", "ఐ": "ai", "ఒ": "o", "ఓ": "oo", "ఔ": "au",
    "క": "ka", "ఖ": "kha", "గ": "ga", "ఘ": "gha", "ఙ": "nga",
    "చ": "ca", "ఛ": "cha", "జ": "ja", "ఝ": "jha", "ఞ": "nya",
    "ట": "ta", "ఠ": "tha", "డ": "da", "ఢ": "dha", "ణ": "na",
    "త": "ta", "ద": "da", "ధ": "dha", "న": "na",
    "ప": "pa", "ఫ": "pha", "బ": "ba", "భ": "bha", "మ": "ma",
    "య": "ya", "ర": "ra", "ల": "la", "వ": "va",
    "శ": "sha", "ష": "ssa", "స": "sa", "హ": "ha",
    "ా": "aa", "ి": "i", "ీ": "ii", "ు": "u", "ూ": "uu",
    "ే": "e", "ై": "ai", "ో": "oo", "ౌ": "au", "్": "",
}
_URDU = {
    "ا": "a", "آ": "aa", "إ": "i", "ی": "y", "ي": "y", "ؤ": "u",
    "ب": "b", "پ": "p", "ت": "t", "ٹ": "tt", "ث": "s", "ج": "j",
    "چ": "ch", "ح": "h", "خ": "kh", "د": "d", "ڈ": "dd", "ذ": "z",
    "ر": "r", "ڑ": "rr", "ز": "z", "ژ": "zh", "س": "s", "ش": "sh",
    "ص": "s", "ض": "z", "ط": "t", "ظ": "z", "ع": "a", "غ": "gh",
    "ف": "f", "ق": "q", "ک": "k", "ك": "k", "گ": "g", "ل": "l",
    "م": "m", "ن": "n", "و": "o", "ہ": "h", "ه": "h", "ے": "e",
    "ء": "", "َ": "a", "ِ": "i", "ُ": "u", "ٓ": "aa", "ّ": "",
    "ْ": "", "،": ",", "؟": "?", "۔": ".",
}

_SCRIPTS = {
    "devanagari": _DEVANAGARI,
    "bengali": _BENGALI,
    "tamil": _TAMIL,
    "telugu": _TELUGU,
    "urdu": _URDU,
    "latin": {},
}

# Dependent vowel signs + viramas. Needed to drop the inherent consonant
# vowel (a) before a mātrā and to form conjuncts.
_META = {
    "devanagari": {
        "virama": {"्"},
        "vowels": set("ािीुूेैोौ"),
    },
    "bengali": {
        "virama": {"্"},
        "vowels": set("ািীুূেৈোৌ"),
    },
    "tamil": {
        "virama": {"்"},
        "vowels": set("ாிீுூேைோௌ"),
    },
    "telugu": {
        "virama": {"్"},
        "vowels": set("ాిీుూేైోౌ"),
    },
    "urdu": {
        "virama": {"ْ"},
        "vowels": set("َُِٓ"),
    },
    "latin": {"virama": set(), "vowels": set()},
}


def _redact(value: Any) -> str:
    return _SECRET_RE.sub(lambda m: m.group(0)[:4] + "***MASKED***", str(value))[:300]


def _text(value: Any, limit: int = 20000) -> str:
    s = str(value or "")
    if len(s) > limit:
        raise ValueError(f"input too long (max {limit})")
    if _URL_RE.match(s.strip()):
        raise ValueError("URL input rejected")
    if ".." in s and len(s) < 512:
        raise ValueError("path-like input rejected")
    return s


def _script(value: Any) -> str:
    s = str(value or "").strip().lower()
    if s not in _SCRIPTS:
        raise ValueError("script must be one of: " + ", ".join(sorted(_SCRIPTS)))
    return s


def _stamp() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def _fresh() -> dict[str, Any]:
    return {"version": _VERSION, "rules": {}, "seq": 0}


def _load() -> dict[str, Any]:
    os.makedirs(_BASE, exist_ok=True)
    try:
        with open(_RULES, "r", encoding="utf-8") as fh:
            d = json.load(fh)
        if isinstance(d, dict) and isinstance(d.get("rules"), dict):
            d.setdefault("seq", 0)
            return d
    except (OSError, ValueError):
        pass
    return _fresh()


def _save(state: dict[str, Any]) -> None:
    os.makedirs(_BASE, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".tr_", dir=_BASE)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(state, fh, ensure_ascii=False, sort_keys=True)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, _RULES)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def _append(row: dict[str, Any]) -> None:
    try:
        os.makedirs(_BASE, exist_ok=True)
        with open(_AUDIT, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    except OSError:
        pass


def _audit(act: str, detail: Any = "") -> None:
    body = {"ts": _stamp(), "act": _redact(act)[:80], "d": _redact(detail)}
    _append(dict(body, hash=hashlib.sha256(
        json.dumps(body, sort_keys=True).encode("utf-8")).hexdigest()))


def _ok(op: str, **kw: Any) -> dict[str, Any]:
    out = {"ok": True, "op": op}
    out.update(kw)
    return out


def _err(op: str, reason: str) -> dict[str, Any]:
    return {"ok": False, "op": op, "error": _redact(reason)}


def _reverse(table: dict[str, str]) -> dict[str, str]:
    # Last occurrence wins: common consonants (न/न, त/त) appear later in the
    # maps than their rare homophones (ण, ट).
    out: dict[str, str] = {}
    for char, latin in table.items():
        if latin:
            out[latin] = char
    return {k: out[k] for k in sorted(out, key=len, reverse=True)}


def _custom_rules() -> dict[str, str]:
    return _load()["rules"]


def romanize(text: str, src: str = "devanagari") -> str:
    text = unicodedata.normalize("NFC", _text(text))
    src = _script(src)
    table = dict(_SCRIPTS[src])
    table.update({k: v for k, v in _custom_rules().items()})
    meta = _META[src]
    viramas = set(meta["virama"])
    matras = set(meta["vowels"])
    keys = sorted([k for k in table if len(k) > 1], key=len, reverse=True)
    out: list[str] = []
    i = 0
    while i < len(text):
        ch = text[i]
        matched = False
        for k in keys:
            if text.startswith(k, i):
                out.append(table[k])
                i += len(k)
                matched = True
                break
        if matched:
            continue
        if ch in viramas:
            # Conjunct: strip inherent vowel of the preceding consonant.
            if out and out[-1].endswith("a") and len(out[-1]) > 1:
                out[-1] = out[-1][:-1]
            i += 1
            continue
        token = table.get(ch, ch)
        if ch in matras and token and out and out[-1].endswith("a") and len(out[-1]) > 1:
            out[-1] = out[-1][:-1]
        out.append(token)
        i += 1
    # Drop leading/trailing spaces from unmatched characters, collapse runs.
    return re.sub(r"\s+", " ", "".join(out)).strip()


def _combos(target: str) -> dict[str, str]:
    """Bare-consonant + dependent-vowel combos, e.g. 'te' -> 'ते'."""
    table = _SCRIPTS[target]
    rev = _reverse(table)
    vowels = {latin: char for char, latin in table.items()
              if char in _META[target]["vowels"] and latin}
    bare = {latin[:-1]: char for latin, char in rev.items()
            if latin.endswith("a") and len(latin) > 1}
    out: dict[str, str] = {}
    for blatin, bchar in bare.items():
        for vlatin, vchar in vowels.items():
            out[blatin + vlatin] = bchar + vchar
    return {k: out[k] for k in sorted(out, key=len, reverse=True)}


def deromanize(text: str, dst: str = "devanagari") -> str:
    text = _text(text)
    dst = _script(dst)
    if dst == "latin":
        return text
    rev = dict(_reverse(_SCRIPTS[dst]))
    rev.update({k: v for k, v in _reverse(_custom_rules()).items()})
    keys = sorted(rev, key=len, reverse=True)
    combos = _combos(dst)
    combo_keys = sorted(combos, key=len, reverse=True)
    out: list[str] = []
    i = 0
    while i < len(text):
        low = text[i:].lower()
        matched = False
        for k in combo_keys:
            if low.startswith(k):
                out.append(combos[k])
                i += len(k)
                matched = True
                break
        if matched:
            continue
        for k in keys:
            if low.startswith(k):
                out.append(rev[k])
                i += len(k)
                matched = True
                break
        if not matched:
            out.append(text[i])
            i += 1
    return "".join(out)


def transliterate(text: str, src: str = "devanagari",
                  dst: str = "latin") -> str:
    src = _script(src)
    dst = _script(dst)
    if src == dst:
        return _text(text)
    latin = romanize(text, src) if src != "latin" else _text(text)
    if dst == "latin":
        return latin
    return deromanize(latin, dst)


def rule_add(src_char: str, latin: str, confirm: str = "") -> dict[str, Any]:
    src_char = _text(src_char, 16)
    latin = _text(latin, 32)
    if len(src_char) != 1:
        raise ValueError("src_char must be exactly one character")
    if not latin or len(latin) > 16:
        raise ValueError("latin must be 1-16 chars")
    if confirm != "ADD RULE":
        return _err("rule_add", "confirm must be 'ADD RULE'")
    state = _load()
    existed = src_char in state["rules"]
    state["rules"][src_char] = latin
    state["seq"] += 1
    _save(state)
    _audit("rule_add", f"{src_char}->{latin}")
    return _ok("rule_add", src=src_char, latin=latin, updated=existed)


def rule_remove(src_char: str, confirm: str = "") -> dict[str, Any]:
    src_char = _text(src_char, 16)
    if confirm != "REMOVE RULE":
        return _err("rule_remove", "confirm must be 'REMOVE RULE'")
    state = _load()
    removed = state["rules"].pop(src_char, None) is not None
    _save(state)
    _audit("rule_remove", src_char)
    return _ok("rule_remove", src=src_char, removed=removed)


def rule_list() -> dict[str, Any]:
    rules = _custom_rules()
    return _ok("rule_list", rules=dict(sorted(rules.items())), count=len(rules))


def events(limit: int = 20) -> dict[str, Any]:
    limit = max(1, min(int(limit), 200))
    rows: list[dict[str, Any]] = []
    try:
        with open(_AUDIT, "r", encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    try:
                        rows.append(json.loads(line))
                    except ValueError:
                        continue
    except OSError:
        pass
    return {"ok": True, "op": "events", "events": rows[-limit:],
            "count": min(len(rows), limit)}


def stats() -> dict[str, Any]:
    return _ok("stats", version=_VERSION, upstreams=list(_UPSTREAMS),
               license=_LICENSE, scripts=sorted(_SCRIPTS),
               custom_rules=len(_custom_rules()))


def clean(confirm: str = "") -> dict[str, Any]:
    if confirm != "CLEAN ALL":
        return _err("clean", "confirm must be 'CLEAN ALL'")
    _save(_fresh())
    _audit("clean", "rules reset")
    return _ok("clean", cleaned=True)


def tool_indic_translit(op: str = "check", text: str = "", texts: str = "",
                        src: str = "devanagari", dst: str = "latin",
                        delimiter: str = "\n", src_char: str = "",
                        latin: str = "", confirm: str = "",
                        limit: int = 20) -> dict[str, Any]:
    """Indic transliteration dispatcher — never raises."""
    op = str(op or "check").strip().lower().replace("-", "_")
    try:
        if op in ("check", "version"):
            return _ok(op, version=_VERSION, upstreams=list(_UPSTREAMS),
                       license=_LICENSE, scripts=sorted(_SCRIPTS))
        if op in ("romanize", "to_latin"):
            out = romanize(text, src)
            _audit("romanize", f"{src} chars={len(text)}")
            return _ok("romanize", src=src, output=out)
        if op in ("deromanize", "from_latin"):
            out = deromanize(text, dst)
            _audit("deromanize", f"{dst} chars={len(text)}")
            return _ok("deromanize", dst=dst, output=out)
        if op in ("transliterate", "convert"):
            out = transliterate(text, src, dst)
            _audit("transliterate", f"{src}->{dst} chars={len(text)}")
            return _ok("transliterate", src=src, dst=dst, output=out)
        if op == "batch":
            rows = [x.strip() for x in _text(texts or text, 50000).split(_text(delimiter, 8)) if x.strip()]
            if not rows or len(rows) > 1000:
                raise ValueError("texts must contain 1-1000 non-empty lines")
            out = []
            for item in rows:
                try:
                    out.append({"input": item, "output": transliterate(item, src, dst)})
                except ValueError as exc:
                    out.append({"input": item, "output": "", "error": _redact(str(exc))})
            return _ok("batch", count=len(out), results=out)
        if op == "rule_add":
            return rule_add(src_char, latin, confirm)
        if op == "rule_remove":
            return rule_remove(src_char, confirm)
        if op == "rule_list":
            return rule_list()
        if op in ("events", "audit"):
            return events(limit)
        if op == "stats":
            return stats()
        if op == "clean":
            return clean(confirm)
        return _err(op, f"unknown op: {op}")
    except Exception as exc:
        return _err(op, f"{type(exc).__name__}: {exc}")


def handle_indic_translit_command(text: str, user_input: str = "") -> str:
    parts = str(text or "").split()
    op = parts[1] if len(parts) > 1 else "check"
    kv: dict[str, str] = {}
    for item in parts[2:]:
        if "=" in item:
            k, v = item.split("=", 1)
            kv[k.strip().lower()] = v.strip()
    kwargs: dict[str, Any] = {k: v for k, v in kv.items() if k in (
        "text", "texts", "src", "dst", "delimiter", "src_char", "latin",
        "confirm", "limit")}
    if "limit" in kwargs:
        try:
            kwargs["limit"] = int(kwargs["limit"])
        except ValueError:
            return _redact("invalid integer for limit")
    if op in ("romanize", "to_latin", "deromanize", "from_latin",
              "transliterate", "convert") and "text" not in kwargs:
        kwargs["text"] = " ".join(x for x in parts[2:] if "=" not in x)
    return json.dumps(tool_indic_translit(op=op, **kwargs), ensure_ascii=False)


__all__ = [
    "tool_indic_translit", "handle_indic_translit_command", "romanize",
    "deromanize", "transliterate", "rule_add", "rule_remove", "rule_list",
    "events", "stats", "clean", "VERSION",
]

VERSION = _VERSION
