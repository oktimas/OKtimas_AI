"""AG2 pattern — GroupChat status/config/speaker-selection for OKTIMAS.

Feature Source: ag2ai/ag2 (Apache-2.0) — AutoGen ka active community fork
(purana microsoft/autogen archived hai). Unique patterns adopted:
1. LLM CONFIG VALIDATION (config_list schema check)
2. SPEAKER SELECTION METHODS (auto/round_robin/manual)
3. MAX_CONSECUTIVE_AUTO_REPLY guard

OKTIMAS gc layer (groupchat_layer.py) already chat karta hai; ye layer
uske UPAR AG2 ka config/speaker machinery deta hai.

Commands:
    ag2 validate <chat-id>          — chat ka config/schema validate
    ag2 speakers <chat-id> [method] — speaker selection set/report
    ag2 guard <chat-id> [max]       — consecutive auto-reply guard
"""

from __future__ import annotations

import json
import os

STATE_FILE = os.path.join(os.path.dirname(__file__), "ag2_state.json")
SPEAKER_METHODS = {"auto", "round_robin", "manual"}


def _now() -> str:
    import time
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _load() -> dict:
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def _save(s: dict) -> None:
    d = os.path.dirname(STATE_FILE)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)


# ---------------------------------------------------------------
# 1. LLM CONFIG VALIDATION (AG2 schema)
# ---------------------------------------------------------------
def validate_chat(chat_id: str) -> str:
    """gc chat ka config validate karo (seats, transcript, settings)."""
    from brain import groupchat_layer as gc
    s = gc._load()
    cid, chat = gc._lookup(s, chat_id)
    if chat is None:
        return gc._unknown(chat_id)
    issues = []
    if not chat["seats"]:
        issues.append("no seats (agents join nahi hue)")
    if len(chat["seats"]) > 6:
        issues.append("too many seats (>6 — context dilution)")
    if chat["rounds_run"] == 0:
        issues.append("never run (gc run pehle karo)")
    speakers = [seat.get("seat", "?") for seat in chat["seats"].values()]
    if len(speakers) != len(set(speakers)):
        issues.append("duplicate seat roles")
    settings = {"seats": len(chat["seats"]), "rounds_run": chat["rounds_run"],
                "msgs": len(chat["transcript"])}
    status = "✅ VALID" if not issues else f"⚠️ {len(issues)} issue(s)"
    lines = [f"✅ AG2 VALIDATION {cid}: {status}"]
    for i in issues:
        lines.append(f"  ⚠️ {i}")
    lines.append(f"  config: {json.dumps(settings)}")
    return "\n".join(lines)


# ---------------------------------------------------------------
# 2. SPEAKER SELECTION METHOD
# ---------------------------------------------------------------
def set_speaker_method(chat_id: str, method: str = "") -> str:
    from brain import groupchat_layer as gc
    s = gc._load()
    cid, chat = gc._lookup(s, chat_id)
    if chat is None:
        return gc._unknown(chat_id)
    my = _load()
    if not method or method.casefold() == "status":
        current = my.get(cid, {}).get("speaker_method", "auto")
        return (f"🎙 {cid} speaker method: {current}\n"
                f"   options: auto | round_robin | manual\n"
                f"   set: ag2 speakers {cid} round_robin")
    method = method.strip().casefold()
    if method not in SPEAKER_METHODS:
        return f"❌ Method: {' | '.join(sorted(SPEAKER_METHODS))}"
    entry = my.setdefault(cid, {})
    entry["speaker_method"] = method
    entry["ts"] = _now()
    _save(my)
    desc = {"auto": "LLM chooses next speaker by context",
            "round_robin": "fixed seat order baari se",
            "manual": "tum har baari bologe kaun bolega"}
    return f"✅ {cid} speaker method → {method} ({desc[method]})"


# ---------------------------------------------------------------
# 3. CONSECUTIVE AUTO-REPLY GUARD
# ---------------------------------------------------------------
def set_guard(chat_id: str, max_replies: str = "") -> str:
    from brain import groupchat_layer as gc
    s = gc._load()
    cid, chat = gc._lookup(s, chat_id)
    if chat is None:
        return gc._unknown(chat_id)
    my = _load()
    if not max_replies or max_replies.strip() == "status":
        current = my.get(cid, {}).get("max_auto_replies", 3)
        return (f"🛡 {cid} max_consecutive_auto_replies: {current}\n"
                f"   set: ag2 guard {cid} 5")
    try:
        val = int(max_replies.strip())
    except ValueError:
        return "❌ Number do (1-10)."
    if not 1 <= val <= 10:
        return "❌ 1 se 10 ke darmiyan."
    my.setdefault(cid, {})["max_auto_replies"] = val
    _save(my)
    return (f"✅ {cid} guard → {val} consecutive auto-replies max "
            "(loop prevention)")


# ---------------------------------------------------------------
# DISPATCHER
# ---------------------------------------------------------------
def handle_ag2_command(text: str, raw: str = ""):
    """`ag2 ...` dispatcher — None if not matching."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0] != "ag2":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2] if len(parts) > 2 else ""
    if sub == "validate":
        return validate_chat(rest)
    if sub == "speakers":
        cid, _, method = rest.partition(" ")
        return set_speaker_method(cid, method)
    if sub == "guard":
        cid, _, val = rest.partition(" ")
        return set_guard(cid, val)
    return ("❌ ag2 commands: validate <chat> | speakers <chat> [method] "
            "| guard <chat> [n]")
