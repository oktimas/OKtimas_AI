# -*- coding: utf-8 -*-
r"""Language Detect Layer — native stdlib port of 3 language-ID repos.

Upstreams (verbatim LICENSE + ORIGIN in ``external/lang_detect/``):
  * pemistahl/lingua-py  — MIT-Apache dual (Apache-2.0 LICENSE fetched)
  * google/cld3          — Apache-2.0 (local clone LICENSE)
  * Mimino666/langdetect — Apache-2.0 (local clone LICENSE)

Reconstruction 2026-11-30, repos #44/#45/#46 of Hassan's 87-repo list.
Ported pattern: fast, offline language identification from character n-gram
frequency profiles with script detection (Latin/Arabic/Devanagari/CJK),
per-language scoring, confidence margin, batch detect, and trainable profiles.

No compiled CLD3 model, no network, no heavy dependency. Never raises.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
import time
from collections import Counter
from typing import Any, Iterable

_VERSION = "1.0.0"
_UPSTREAMS = ("pemistahl/lingua-py", "google/cld3", "Mimino666/langdetect")
_LICENSE = "Apache-2.0"

_BASE = os.environ.get(
    "OKTIMAS_LANG_DETECT_DIR",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"),
)
_PROFILES = os.path.join(_BASE, "lang_detect_profiles.json")
_AUDIT = os.path.join(_BASE, "lang_detect_audit.jsonl")

_NAME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_-]{0,31}$")
_SECRET_RE = re.compile(
    r"(sk-[A-Za-z0-9_\-]{8,}|ghp_[A-Za-z0-9]{8,}|AKIA[A-Z0-9]{8,}"
    r"|Bearer\s+[A-Za-z0-9._\-]{8,}"
    r"|(?:api[_-]?key|token|secret)=[A-Za-z0-9._\-]{8,})",
    re.IGNORECASE,
)
_URL_RE = re.compile(r"^(https?|ftp|file|ws|wss)://", re.IGNORECASE)

_SCRIPTS = {
    "arabic": re.compile(r"[\u0600-\u06FF]"),
    "devanagari": re.compile(r"[\u0900-\u097F]"),
    "cjk": re.compile(r"[\u4E00-\u9FFF\u3040-\u30FF]"),
    "cyrillic": re.compile(r"[\u0400-\u04FF]"),
    "greek": re.compile(r"[\u0370-\u03FF]"),
}

# Tiny built-in unigram frequency signatures (normalized words). Real
# discrimination comes from script + n-gram overlap; these are reproducible
# seeds, not copies of upstream model weights.
_BUILTIN = {
    "en": "the and that with have this from they would there been what when which your about into them than some more very will just can now any our out",
    "ur": "کے کی میں سے ہے ایک یہ نہیں ہیں کر ان کا تو گئی جیسے بھی کچھ اپنی وقت کوئی کیا ہے",
    "hi": "के की में से है एक यह नहीं हैं कर अन का तो भी कुछ अपनी समय कोई क्या था",
    "ar": "في من على إلى عن مع هذا التي الذي كان تكون كما بعد قبل بين قد غير كل بعض",
    "fr": "le la les de des un une et est il que qui ne pas pour avec sur plus cet cette dans",
    "de": "der die das und ist nicht mit für auf ein eine den dem des auch als von zu zum zur",
    "es": "el la los las de un una y es en que no por con para como más pero sus su al del",
    "zh": "的一是在不了有和人这中大为上个国我以要他时来用们生到作地于出就分对成会可主发年动同工也能下过子说产种面而方后多定行学法所民得经十三之进着等部度家电力里如水化高自二理起小物现实加量都两体制机当使点从业本去把性好应开它合还因由其些然前外天政四日那社义事平形相全表间样与关各重新线内数正心反你明看原又么利比或但质气第向道命此变条只没结解问意建月公无系军很情者最立代想已通并提直题党程展五果料象员革位入常文总次品式活设及管特件长求老头基资边流路级少图山统接知较将组见计别她手角期根论运农指几九区强放决西被干做必战先回则任取据处队南给色光门即保治北造百规热领七海口东导器压志世金增争济阶油思术极交受联什认六共权收证改清己美再采转更单风切打白教速花带安场身车例真务具万每目至达走积示议声报斗完类八离华名确才科张信马节话米整空元况今集温传土许步群广石记需段研界拉林律叫且究观越织装影算低持音众书布复容儿须际商非验连断深难近矿千周委素技备半办青省列习响约支般史感劳便团往酸历市克何除消构府称太准精值号率族维划选标写存候毛亲快效斯院查江型眼王按格养易置派层片始却专状育厂京识适属圆包火住调满县局照参红细引听该铁价严龙飞",
}

# Script → likely languages (used as a prior, never a hard decision).
_SCRIPT_PRIOR = {
    "arabic": ("ur", "ar"),
    "devanagari": ("hi",),
    "cjk": ("zh",),
    "cyrillic": ("ru",),
    "greek": ("el",),
}


def _redact(value: Any) -> str:
    return _SECRET_RE.sub(lambda m: m.group(0)[:4] + "***MASKED***", str(value))[:300]


def _text(value: Any, limit: int = 20000) -> str:
    s = str(value or "")
    if len(s) > limit:
        raise ValueError(f"input too long (max {limit})")
    if _URL_RE.match(s.strip()):
        raise ValueError("URL input rejected")
    if ".." in s or (len(s) < 256 and ("/" in s or "\\" in s)):
        raise ValueError("path-like input rejected")
    return s


def _name(value: Any, what: str = "lang") -> str:
    s = str(value or "").lower()
    if not _NAME_RE.match(s):
        raise ValueError(f"invalid {what}: 1-32 chars [A-Za-z0-9_-]")
    return s


def _stamp() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def _fresh() -> dict[str, Any]:
    return {"version": _VERSION, "profiles": {}, "seq": 0}


def _load() -> dict[str, Any]:
    os.makedirs(_BASE, exist_ok=True)
    try:
        with open(_PROFILES, "r", encoding="utf-8") as fh:
            d = json.load(fh)
        if isinstance(d, dict) and isinstance(d.get("profiles"), dict):
            d.setdefault("seq", 0)
            return d
    except (OSError, ValueError):
        pass
    return _fresh()


def _save(state: dict[str, Any]) -> None:
    os.makedirs(_BASE, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".ld_", dir=_BASE)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(state, fh, ensure_ascii=False, sort_keys=True)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, _PROFILES)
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


def _ngrams(text: str, n: int = 3) -> Counter:
    s = re.sub(r"\s+", " ", text.lower())
    return Counter(s[i:i + n] for i in range(max(0, len(s) - n + 1)))


def _profile_from_corpus(corpus: str, n: int = 3) -> dict[str, Any]:
    grams = _ngrams(corpus, n)
    total = sum(grams.values()) or 1
    chars = Counter(c for c in corpus.lower() if not c.isspace())
    chars_total = sum(chars.values()) or 1
    return {
        "n": n, "tokens": len(grams),
        "grams": {k: round(v / total, 6) for k, v in grams.most_common(256) if k.strip()},
        # Unigram fallback: essential for scripts without spaces (CJK/Arabic).
        "unigrams": {k: round(v / chars_total, 6)
                     for k, v in chars.most_common(512)},
    }


def _script(text: str) -> str:
    for name, pattern in _SCRIPTS.items():
        if pattern.search(text):
            return name
    return "latin"


def _score(text: str, profile: dict[str, Any]) -> float:
    grams = _ngrams(text, int(profile.get("n", 3)))
    total = sum(grams.values()) or 1
    table = profile.get("grams", {})
    hits = sum((freq / total) * table.get(g, 0.0) for g, freq in grams.items())
    self_sim = sum((freq / total) ** 2 for freq in grams.values())
    best = min(1.0, hits / self_sim) if self_sim > 0 else 0.0
    # Unigram fallback for scripts without word spaces.
    chars = Counter(c for c in text.lower() if not c.isspace())
    chars_total = sum(chars.values()) or 1
    utable = profile.get("unigrams", {})
    if utable and chars_total:
        uhits = sum((v / chars_total) * utable.get(k, 0.0)
                    for k, v in chars.items())
        best = max(best, min(1.0, uhits))
    return round(best, 6)


def profile_add(lang: str, corpus: str, n: int = 3,
                replace: bool = False) -> dict[str, Any]:
    lang = _name(lang)
    corpus = _text(corpus)
    n = int(n)
    if n not in (2, 3, 4):
        raise ValueError("n must be 2, 3 or 4")
    state = _load()
    if lang in state["profiles"] and not replace:
        return _ok("profile_add", lang=lang, created=False,
                   note="exists (use replace=True)")
    state["profiles"][lang] = _profile_from_corpus(corpus, n)
    state["seq"] += 1
    _save(state)
    _audit("profile_add", lang)
    return _ok("profile_add", lang=lang, created=True,
               tokens=state["profiles"][lang]["tokens"])


def profile_remove(lang: str, confirm: str = "") -> dict[str, Any]:
    lang = _name(lang)
    if confirm != "REMOVE " + lang:
        return _err("profile_remove", "confirm must be 'REMOVE <lang>'")
    state = _load()
    existed = state["profiles"].pop(lang, None) is not None
    _save(state)
    _audit("profile_remove", lang)
    return _ok("profile_remove", lang=lang, removed=existed)


def profile_list() -> dict[str, Any]:
    state = _load()
    all_langs = sorted(set(_BUILTIN) | set(state["profiles"]))
    custom = sorted(state["profiles"])
    return _ok("profile_list", builtin=list(_BUILTIN), custom=custom,
               languages=all_langs, count=len(all_langs))


def detect(text: str, top_k: int = 3, min_confidence: float = 0.0,
           langs: str = "") -> dict[str, Any]:
    text = _text(text, 5000)
    if len(text.strip()) < 2:
        raise ValueError("text too short (min 2 chars)")
    top_k = max(1, min(int(top_k), 10))
    min_confidence = float(min_confidence)
    if not (0.0 <= min_confidence <= 1.0):
        raise ValueError("min_confidence must be 0-1")
    state = _load()
    pool: dict[str, Any] = {}
    for lang, corpus in _BUILTIN.items():
        pool.setdefault(lang, _profile_from_corpus(corpus))
    for lang, prof in state["profiles"].items():
        pool[lang] = prof
    if langs.strip():
        wanted = [_name(x) for x in langs.split(",") if x.strip()]
        missing = [x for x in wanted if x not in pool]
        if missing:
            raise ValueError("unknown language(s): " + ",".join(missing))
        pool = {k: v for k, v in pool.items() if k in wanted}
    script = _script(text)
    prior = _SCRIPT_PRIOR.get(script, ())
    ranked = []
    for lang, prof in pool.items():
        score = _score(text, prof)
        if prior and lang in prior:
            score = min(1.0, score * 1.25)
        ranked.append({"lang": lang, "score": score})
    ranked.sort(key=lambda x: (-x["score"], x["lang"]))
    # When every profile scores 0 (e.g. unseen CJK text), fall back to the
    # script prior rather than alphabetically picking a wrong language.
    if ranked and ranked[0]["score"] == 0.0 and prior:
        ranked.sort(key=lambda x: (x["lang"] not in prior, x["lang"]))
    ranked = [r for r in ranked if r["score"] >= min_confidence][:top_k]
    if not ranked:
        return {"lang": "und", "script": script, "confidence": 0.0,
                "candidates": [], "note": "below min_confidence"}
    best = ranked[0]
    margin = round(best["score"] - (ranked[1]["score"] if len(ranked) > 1 else 0.0), 6)
    return {"lang": best["lang"], "script": script,
            "confidence": best["score"], "margin": margin,
            "candidates": ranked}


def detect_batch(texts: str, delimiter: str = "\n",
                 top_k: int = 1) -> dict[str, Any]:
    texts = _text(texts, 50000)
    delimiter = _text(delimiter, 8)
    rows = [x.strip() for x in texts.split(delimiter) if x.strip()]
    if not rows or len(rows) > 1000:
        raise ValueError("texts must contain 1-1000 non-empty lines")
    out = []
    for item in rows:
        try:
            r = detect(item, top_k=top_k)
            out.append({"text": item[:120], "lang": r["lang"],
                        "confidence": r["confidence"]})
        except ValueError as exc:
            out.append({"text": item[:120], "lang": "und",
                        "confidence": 0.0, "error": _redact(str(exc))})
    return {"count": len(out), "results": out}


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
    state = _load()
    return _ok("stats", version=_VERSION, upstreams=list(_UPSTREAMS),
               license=_LICENSE, builtin=len(_BUILTIN),
               custom=len(state["profiles"]), profiles_file=_PROFILES)


def clean(confirm: str = "") -> dict[str, Any]:
    if confirm != "CLEAN ALL":
        return _err("clean", "confirm must be 'CLEAN ALL'")
    _save(_fresh())
    _audit("clean", "profiles reset")
    return _ok("clean", cleaned=True)


def tool_lang_detect(op: str = "check", text: str = "", texts: str = "",
                     lang: str = "", corpus: str = "", langs: str = "",
                     delimiter: str = "\n", n: int = 3, top_k: int = 3,
                     min_confidence: float = 0.0, replace: bool = False,
                     confirm: str = "", limit: int = 20) -> dict[str, Any]:
    """Language Detect dispatcher — never raises, always returns a dict."""
    op = str(op or "check").strip().lower().replace("-", "_")
    try:
        if op in ("check", "version"):
            return _ok(op, version=_VERSION, upstreams=list(_UPSTREAMS),
                       license=_LICENSE, builtin=list(_BUILTIN))
        if op in ("detect", "classify"):
            r = detect(text, top_k, min_confidence, langs)
            _audit("detect", f"chars={len(text)} result={r.get('lang','?')}")
            return _ok("detect", **r)
        if op == "detect_batch":
            r = detect_batch(texts or text, delimiter, top_k)
            _audit("detect_batch", f"count={r['count']}")
            return _ok("detect_batch", **r)
        if op in ("profile_add", "train"):
            return profile_add(lang, corpus, n, replace)
        if op in ("profile_remove", "untrain"):
            return profile_remove(lang, confirm)
        if op in ("profile_list", "profiles"):
            return profile_list()
        if op in ("events", "audit"):
            return events(limit)
        if op == "stats":
            return stats()
        if op == "clean":
            return clean(confirm)
        return _err(op, f"unknown op: {op}")
    except Exception as exc:
        return _err(op, f"{type(exc).__name__}: {exc}")


def handle_lang_detect_command(text: str, user_input: str = "") -> str:
    parts = str(text or "").split()
    op = parts[1] if len(parts) > 1 else "check"
    kv: dict[str, str] = {}
    for item in parts[2:]:
        if "=" in item:
            k, v = item.split("=", 1)
            kv[k.strip().lower()] = v.strip()
    kwargs: dict[str, Any] = {}
    for key, value in kv.items():
        if key == "replace":
            kwargs[key] = value.lower() in ("1", "true", "yes", "on")
        elif key in ("n", "top_k", "limit"):
            try:
                kwargs[key] = int(value)
            except ValueError:
                return _redact(f"invalid integer for {key}")
        elif key == "min_confidence":
            try:
                kwargs[key] = float(value)
            except ValueError:
                return _redact("invalid float for min_confidence")
        else:
            kwargs[key] = value
    # Free-form trailing text after the op is the detection input.
    if op in ("detect", "classify") and "text" not in kwargs:
        kwargs["text"] = " ".join(
            x for x in parts[2:] if "=" not in x) or text.split(op, 1)[-1].strip()
    return json.dumps(tool_lang_detect(op=op, **kwargs), ensure_ascii=False)


__all__ = [
    "tool_lang_detect", "handle_lang_detect_command", "detect", "detect_batch",
    "profile_add", "profile_remove", "profile_list", "events", "stats",
    "clean", "VERSION",
]

VERSION = _VERSION
