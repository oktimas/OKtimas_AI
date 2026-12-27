"""OKTIMAS Urdu NLP Layer — brain/urdu_nlp.py

Feature patterns implemented (house impl, zero heavy deps):
  urduhack/urduhack   -> Urdu text normalization + tokenization
                         (diacritics removal, punct handling)
  pemistahl/lingua-py -> language detection (script-based heuristic:
                         Unicode block ranges — Arabic script vs Latin
                         vs Devanagari vs CJK)
  Mimino666/langdetect -> detect ratio voting (script ratios)

Commands (via handle_urdu_command, `urdu ...`):
    urdu detect <text>          — language/script detection + ratios
    urdu normalize <text>       — normalize Urdu text (spaces, diacritics)
    urdu tokens <text>          — Urdu word tokenizer
    urdu roman2urdu <text>      — transliteration map (common words)
    urdu stats <text>           — urdu/latin/other char percentages
"""

from __future__ import annotations

import json
import os
import re
import unicodedata

STATE_FILE = os.path.join(os.path.dirname(__file__), "urdu_nlp.json")

# Unicode script ranges
ARABIC_RANGE = (0x0600, 0x06FF)      # Arabic block (Urdu uses extended)
URDU_EXT_RANGE = (0x0750, 0x077F)    # Urdu-specific extensions
LATIN_RANGE = (0x0041, 0x007A)
DEVANAGARI_RANGE = (0x0900, 0x097F)
CJK_RANGE = (0x4E00, 0x9FFF)

URDU_DIACRITICS = set("\u064B\u064C\u064D\u064E\u064F\u0650\u0651\u0652\u0670")

# Roman-Urdu → Urdu script common word map (starter; extendable)
ROMAN_URDU_MAP = {
    "salam": "سلام", "salaam": "سلام", "kaise": "کیسے", "kaisay": "کیسے",
    "ho": "ہو", "aap": "آپ", "tum": "تم", "mein": "میں", "main": "میں",
    "kya": "کیا", "kyun": "کیوں", "kyu": "کیوں", "nahi": "نہیں",
    "nahin": "نہیں", "haan": "ہاں", "han": "ہاں", "acha": "اچھا",
    "achha": "اچھا", "theek": "ٹھیک", "shukriya": "شکریہ",
    "dost": "دوست", "dosto": "دوستو", "kaam": "کام", "batao": "بتاؤ",
    "karo": "کرو", "karna": "کرنا", "hai": "ہے", "hain": "ہیں",
    "tha": "تھا", "thi": "تھی", "kiye": "کیے", "kra": "کرا",
    "bhai": "بھائی", "bhaiya": "بھائی", "yaar": "یار", "yar": "یار",
    "allah": "اللہ", "mashallah": "ماشاءاللہ", "inshallah": "انشاءاللہ",
    "khuda": "خدا", "shukar": "شکر", "paani": "پانی", "khana": "کھانا",
    "ghar": "گھر", "kaam-kaaj": "کام کاج", "waqt": "وقت", "din": "دن",
    "raat": "رات", "subah": "صبح", "shaam": "شام", "kal": "کل",
    "aaj": "آج", "abhi": "ابھی", "phir": "پھر", "yahan": "یہاں",
    "wahan": "وہاں", "kahan": "کہاں", "kab": "کب", "kitna": "کتنا",
    "kitne": "کتنے", "bohat": "بہت", "bohat": "بہت", "zyada": "زیادہ",
    "kam": "کم", "bara": "بڑا", "chota": "چھوٹا", "naya": "نیا",
    "purana": "پرانا", "sacha": "سچا", "jhoot": "جھوٹ", "pyar": "پیار",
}


def _load() -> dict:
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"checks": 0, "last": None}


def _save(s: dict) -> None:
    d = os.path.dirname(STATE_FILE)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=1)


# ---------------------------------------------------------------
# SCRIPT DETECTION (lingua/langdetect pattern)
# ---------------------------------------------------------------
def _script_of(ch: str) -> str:
    cp = ord(ch)
    if ARABIC_RANGE[0] <= cp <= ARABIC_RANGE[1] or \
            URDU_EXT_RANGE[0] <= cp <= URDU_EXT_RANGE[1]:
        return "urdu"
    if LATIN_RANGE[0] <= cp <= LATIN_RANGE[1]:
        return "latin"
    if DEVANAGARI_RANGE[0] <= cp <= DEVANAGARI_RANGE[1]:
        return "devanagari"
    if CJK_RANGE[0] <= cp <= CJK_RANGE[1]:
        return "cjk"
    if ch.isdigit():
        return "digit"
    if ch.isspace():
        return "space"
    return "other"


def detect_language(text: str) -> str:
    """Language detection with per-script ratios (lingua pattern)."""
    text = str(text or "").strip()
    if not text:
        return {"lang": "empty", "ratios": {}, "verdict": "no text"}
    counts = {}
    total = 0
    for ch in text:
        script = _script_of(ch)
        counts[script] = counts.get(script, 0) + 1
        if script not in ("space", "other"):
            total += 1
    ratios = {k: round(v / max(total, 1), 2) for k, v in counts.items()
              if k not in ("space",)}
    if not total:
        return {"lang": "symbols", "ratios": ratios, "verdict": "symbols only"}
    dominant = max(ratios.items(), key=lambda kv: kv[1])
    lang, ratio = dominant
    if lang == "urdu":
        verdict = ("✅ Urdu (Arabic script)" if ratio >= 0.6
                   else "⚠️ Mixed Urdu-dominant")
    elif lang == "latin":
        # latin could be roman-urdu or english — heuristic via common words
        low = " " + text.casefold() + " "
        roman_words = [w for w in ROMAN_URDU_MAP if f" {w} " in low]
        if len(roman_words) >= 2:
            verdict = (f"⚠️ Roman Urdu detected "
                       f"({', '.join(roman_words[:4])})")
        else:
            verdict = "English/Latin"
    else:
        verdict = lang.title()
    return {"lang": lang, "ratios": ratios, "verdict": verdict}


def urdu_stats(text: str) -> str:
    d = detect_language(text)
    lines = [f"📊 Language stats — verdict: {d['verdict']}"]
    for script, ratio in sorted(d["ratios"].items(), key=lambda kv: -kv[1]):
        bar = "█" * int(ratio * 20)
        lines.append(f"  {script:10} {ratio:>4} {bar}")
    return "\n".join(lines)


# ---------------------------------------------------------------
# NORMALIZATION + TOKENIZATION (urduhack pattern)
# ---------------------------------------------------------------
def normalize_urdu(text: str) -> str:
    """Urdu normalization: NFC, diacritics optional-remove, space fix."""
    text = unicodedata.normalize("NFC", str(text or ""))
    # remove tatweel/kashida stretch chars
    text = text.replace("\u0640", "")
    # collapse repeated whitespace
    text = re.sub(r"[ \t]+", " ", text)
    # trim around Urdu punctuation
    text = re.sub(r"\s+([۔،؟!])", r"\1", text)
    text = re.sub(r"([۔،؟!])(?=[^\s۔،؟!])", r"\1 ", text)
    return text.strip()


def strip_diacritics(text: str) -> str:
    """Remove Arabic-script diacritics (zabar/zer/pesh etc)."""
    return "".join(ch for ch in str(text or "") if ch not in URDU_DIACRITICS)


def tokenize(text: str):
    """Urdu-aware tokenizer: words keep Urdu letters, digits, latin."""
    text = normalize_urdu(text)
    # Urdu letters range + latin + digits as word chars
    tokens = re.findall(
        r"[\u0600-\u06FF\u0750-\u077F]+|[a-zA-Z]+|[0-9]+", text)
    return tokens


def urdu_tokens_report(text: str) -> str:
    toks = tokenize(text)
    if not toks:
        return "❌ Koi token nahi mila."
    urdu_toks = [t for t in toks if _script_of(t[0]) == "urdu"]
    latin_toks = [t for t in toks if _script_of(t[0]) == "latin"]
    lines = [f"🔤 Tokens: {len(toks)} total "
             f"({len(urdu_toks)} urdu, {len(latin_toks)} latin)"]
    lines.append("  First 15: " + " | ".join(toks[:15]))
    return "\n".join(lines)


# ---------------------------------------------------------------
# TRANSLITERATION (IndicXlit pattern — starter map)
# ---------------------------------------------------------------
def roman_to_urdu(text: str) -> str:
    """Word-level roman→urdu using the map; unknown words pass through."""
    words = str(text or "").split()
    out = []
    hits = misses = 0
    for w in words:
        # punctuation alag karo, word key banao, wapis laga do
        m = re.match(r"^(.*?)([.,!?؛:؟]*)$", w)
        core, punct = m.group(1), m.group(2)
        mapped = ROMAN_URDU_MAP.get(core.casefold())
        if mapped:
            out.append(mapped + punct)
            hits += 1
        else:
            out.append(w)
            misses += 1
    result = " ".join(out)
    s = _load()
    s["checks"] = s.get("checks", 0) + 1
    s["last"] = {"t": _now(), "hits": hits, "misses": misses}
    _save(s)
    return result


def _now() -> str:
    import time
    return time.strftime("%Y-%m-%d %H:%M:%S")


def translit_report(text: str) -> str:
    original = str(text or "")
    converted = roman_to_urdu(original)
    words = original.split()
    mapped = sum(1 for w in words
                 if w.casefold().strip(".,!?؛:") in ROMAN_URDU_MAP)
    lines = [f"🔁 Roman→Urdu: {converted}",
             f"   Mapped {mapped}/{len(words)} words "
             f"(map me {len(ROMAN_URDU_MAP)} words hain — extendable)"]
    return "\n".join(lines)


# ---------------------------------------------------------------
# DISPATCHER
# ---------------------------------------------------------------
def handle_urdu_command(text: str, raw: str = ""):
    """`urdu ...` dispatcher — None if not matching."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=1)
    if not parts or parts[0] != "urdu":
        return None
    rest = parts[1] if len(parts) > 1 else ""
    sub, _, body = rest.partition(" ")
    sub = sub.casefold()
    body = body.strip()
    if not body:
        return "❌ Text do — 'urdu detect <text>'"
    if sub == "detect":
        d = detect_language(body)
        return (f"🌐 {d['verdict']} — ratios: {d['ratios']}")
    if sub == "stats":
        return urdu_stats(body)
    if sub == "normalize":
        return f"🧹 Normalized: {normalize_urdu(body)}"
    if sub == "clean":
        return f"🧹 Clean (no diacritics): {strip_diacritics(body)}"
    if sub == "tokens":
        return urdu_tokens_report(body)
    if sub in ("roman2urdu", "translit"):
        return translit_report(body)
    return ("❌ urdu commands: detect | stats | normalize | clean | "
            "tokens | translit <text>")
