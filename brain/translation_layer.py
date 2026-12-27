"""Translation Layer — brain/translation_layer.py

Feature sources adopted (patterns, house impl):
  Helsinki-NLP/Opus-MT      -> MT model routing (language pair registry)
  AI4Bharat/IndicTrans2     -> Indic MT (Urdu focus, pivot through en)
  facebookresearch/fairseq  -> batch translation interface pattern

OKTIMAS fit: translation facade — LLM-first (universal_llm already speaks
100+ languages), deterministic phrase-map fallback for offline, language
pair registry with quality notes.

Commands (via handle_translate_command, `translate ...`):
    translate <text>                    — auto: detect → translate to en/urdu
    translate to <lang> <text>          — explicit target
    translate pairs                     — supported language pairs
"""

from __future__ import annotations

import json
import os
import re
import time

STATE_FILE = os.path.join(os.path.dirname(__file__), "translation_state.json")

# Language pair registry (Opus-MT + IndicTrans2 consensus)
PAIRS = {
    ("ur", "en"): "LLM (excellent) — Urdu ↔ English",
    ("en", "ur"): "LLM (excellent)",
    ("roman-urdu", "ur"): "Deterministic map (offline, fast) + LLM refine",
    ("roman-urdu", "en"): "Pivot: roman→urdu→LLM→en",
    ("hi", "ur"): "LLM (good) — Hindi ↔ Urdu share grammar",
    ("ar", "en"): "LLM (good)",
    ("en", "ar"): "LLM (good)",
    ("any", "en"): "LLM — universal (100+ languages)",
    ("any", "ur"): "LLM — universal",
}

SCRIPT_HINTS = {
    "ur": "Urdu script (Arabic)",
    "en": "English (Latin)",
    "roman-urdu": "Roman Urdu (Latin letters, Urdu grammar)",
    "hi": "Hindi (Devanagari)",
    "ar": "Arabic",
}

# High-quality roman→urdu phrase map (extends urdu_nlp map with sentences)
SENTENCE_MAP = {
    "kya haal hai": "کیا حال ہے",
    "kaise ho aap": "آپ کیسے ہو",
    "aap kaise ho": "آپ کیسے ہو",
    "kya kar rahe ho": "کیا کر رہے ہو",
    "mujhe madad chahiye": "مجھے مدد چاہیے",
    "shukriya bhai": "شکریہ بھائی",
    "allah hafiz": "اللہ حافظ",
    "kaam ho gaya": "کام ہو گیا",
    "kaam ho gaya hai": "کام ہو گیا ہے",
}


def _load() -> dict:
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"translations": 0, "pairs_used": {}}


def _save(s: dict) -> None:
    d = os.path.dirname(STATE_FILE)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=1)


def _now() -> str:
    return time.strftime("%Y-%m-%d %H:%M")


# ---------------------------------------------------------------
# DETECTION (reuse urdu_nlp)
# ---------------------------------------------------------------
def detect_lang(text: str) -> str:
    try:
        from brain.urdu_nlp import detect_language
        d = detect_language(text)
        lang = d["lang"]
        if lang == "latin":
            # roman-urdu vs english
            if "Roman Urdu" in d["verdict"]:
                return "roman-urdu"
            return "en"
        return {"urdu": "ur", "devanagari": "hi", "cjk": "zh"}.get(lang, lang)
    except Exception:
        return "unknown"


# ---------------------------------------------------------------
# OFFLINE DETERMINISTIC PATH (phrase map)
# ---------------------------------------------------------------
def phrase_translate(text: str) -> str:
    """Sentence + word map (offline, instant)."""
    low = " " + str(text or "").strip().casefold().rstrip("?.!") + " "
    # phrase match first (longest)
    for phrase, urdu in sorted(SENTENCE_MAP.items(), key=lambda kv: -len(kv[0])):
        if phrase in low.strip():
            return urdu
    # word-level fallback
    try:
        from brain.urdu_nlp import roman_to_urdu
        return roman_to_urdu(text)
    except Exception:
        return text


# ---------------------------------------------------------------
# LLM PATH
# ---------------------------------------------------------------
def llm_translate(text: str, target: str) -> str:
    try:
        from brain.universal_llm import universal_llm
    except Exception:
        return None
    hint = SCRIPT_HINTS.get(target, target)
    prompt = (f"Translate to {hint}. Reply ONLY with the translation, "
              f"no explanation, preserve tone and meaning.\n\n"
              f"{text[:3000]}")
    try:
        out = str(universal_llm.ask(prompt) or "").strip()
        return out or None
    except Exception:
        return None


# ---------------------------------------------------------------
# MAIN TRANSLATE
# ---------------------------------------------------------------
def translate(text: str, target: str = "", _explicit=None) -> str:
    text = str(text or "").strip()
    if len(text) < 2:
        return "❌ Text do — 'translate <text>' ya 'translate to ur <text>'"
    src = detect_lang(text)
    explicit = bool(_explicit) or bool(target)
    if not target:
        target = "en" if src in ("ur", "roman-urdu") else "ur"
    target = target.casefold()

    # same language → no-op (sirf jab user ne explicitly target diya ho —
    # warna auto-detect ka default flip hona expected behaviour hai)
    if explicit and src == target:
        return f"ℹ️ Source aur target same hain ({src}) — translation nahi chahiye."

    # roman-urdu → urdu: offline deterministic first
    if src == "roman-urdu" and target == "ur":
        offline = phrase_translate(text)
        refined = llm_translate(text, "ur")
        final = refined or offline
        source = "LLM" if refined else "phrase-map (offline)"
    else:
        final = llm_translate(text, target)
        source = "LLM"
        if not final and src == "roman-urdu":
            final = phrase_translate(text)
            source = "phrase-map (offline)"

    if not final:
        return "❌ Translation fail (LLM unavailable aur offline map se match nahi)"

    s = _load()
    s["translations"] = s.get("translations", 0) + 1
    pair = f"{src}->{target}"
    s["pairs_used"][pair] = s["pairs_used"].get(pair, 0) + 1
    _save(s)

    lines = [f"🌐 {src} → {target} ({source}):",
             f"   {final[:500]}"]
    if len(final) > 500:
        lines.append(f"   ... ({len(final)} chars total)")
    return "\n".join(lines)


def pairs_view() -> str:
    s = _load()
    lines = ["🌐 Supported language pairs:"]
    for (src, dst), note in sorted(PAIRS.items()):
        lines.append(f"  {src:10} → {dst:10} {note}")
    used = s.get("pairs_used", {})
    if used:
        lines.append(f"\n  Used: {json.dumps(used, ensure_ascii=False)}")
    lines.append(f"\n  Total translations: {s.get('translations', 0)}")
    return "\n".join(lines)


# ---------------------------------------------------------------
# DISPATCHER
# ---------------------------------------------------------------
def handle_translate_command(text: str, raw: str = ""):
    """`translate ...` dispatcher — None if not matching."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=1)
    if not parts or parts[0] != "translate":
        return None
    rest = parts[1] if len(parts) > 1 else ""
    if rest.casefold() == "pairs":
        return pairs_view()
    m = re.match(r"(?i)^to\s+(\S+)\s+(.+)", rest, re.S)
    if m:
        return translate(m.group(2), m.group(1), _explicit=True)
    return translate(rest)
