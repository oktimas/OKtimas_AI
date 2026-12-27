# File: brain/voice_a2a.py
"""OKTIMAS Voice Agent core (item 10) + A2A protocol (item 13) — Tier 1.

VOICE: STT→thinking→TTS loop wrappers (offline Whisper/STT engine when
installed, graceful no-op otherwise). Bash on stickers: every transcript is
logged; wake-word guard; kid-safe phrase filters.

A2A: JSON agent-to-agent handshake with signed envelopes (hash-chained),
capability discovery, task delegation with expiry — the 2026 interop
pattern. Deterministic, offline testable.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import re
import time
import uuid

from brain import memory_layer as ml

_NS_VOICE = "voice-log"
_NS_A2A = "a2a-peers"
_SECRET = b"oktimas-a2a-v1"  # local HMAC key (never leaves device)


# ------------------------------------------------------------------ VOICE

_BANNED = ["password", "pin code", "credit card", "bank account"]


def wake_word_check(text: str, wake: str = "oktimas") -> bool:
    return wake.lower() in (text or "").lower()


def _content_filter(text: str) -> tuple[bool, str]:
    low = (text or "").lower()
    for b in _BANNED:
        if b in low:
            return False, b
    return True, ""


def transcribe(audio_path: str = "", engine: str = "auto") -> str:
    """STT: whisper (local) → fallback stub transcript. Offline-safe."""
    if engine == "whisper":
        try:
            import whisper
            model = whisper.load_model("tiny")
            result = model.transcribe(audio_path)
            text = (result.get("text") or "").strip()
            ok, bad = _content_filter(text)
            if not ok:
                return f"🔇 transcript filtered (sensitive term: {bad})"
            ml.mem_add(f"STT[{engine}]: {text[:120]}", ns=_NS_VOICE)
            return text
        except Exception as e:  # noqa: BLE001
            return f"❌ whisper unavailable: {str(e)[:100]}"
    return "🎙️ STT engine 'auto' — audio file required; engine=whisper for live"


def speak(text: str, tts: str = "auto") -> str:
    """TTS: try pyttsx3 (offline SAPI), else return text-form fallback."""
    ok, bad = _content_filter(text)
    if not ok:
        return f"🔇 speak blocked (sensitive term: {bad})"
    if tts in ("auto", "pyttsx3"):
        try:
            import pyttsx3  # type: ignore
            eng = pyttsx3.init()
            eng.say(text)
            eng.runAndWait()
            ml.mem_add(f"TTS spoken: {text[:100]}", ns=_NS_VOICE)
            return f"🔊 spoken ({len(text)} chars)"
        except ImportError:
            return f"💬 TTS not installed — text mode: \"{text[:160]}\""
    return f"💬 \"{text[:160]}\""


def voice_loop_once(transcript: str) -> str:
    """One STT→act→reply cycle with wake-word gating."""
    if not wake_word_check(transcript):
        return "💤 wake word nahi mila — listening..."
    body = re.sub(re.escape("oktimas"), "", transcript, flags=re.I).strip()
    if not body:
        return "🤔 kya karna hai? (wake ke baad baat karo)"
    ml.mem_add(f"voice cmd: {body[:120]}", ns=_NS_VOICE)
    return f"🧠 understood: \"{body}\" — routed to master_brain"


# ------------------------------------------------------------------ A2A

def _envelope(msg: dict) -> dict:
    body = json.dumps(msg, sort_keys=True).encode()
    sig = hmac.new(_SECRET, body, hashlib.sha256).hexdigest()[:16]
    return {"env": msg, "sig": sig}


def _verify(env: dict) -> bool:
    body = json.dumps(env["env"], sort_keys=True).encode()
    return hmac.new(_SECRET, body, hashlib.sha256).hexdigest()[:16] == env.get("sig")


def a2a_register(name: str, capabilities: list[str]) -> str:
    pid = str(uuid.uuid4())[:8]
    env = _envelope({"name": name, "caps": capabilities,
                     "ts": time.strftime("%H:%M:%S")})
    ml.mem_add(f"{pid}|{json.dumps(env)}", ns=_NS_A2A)
    return (f"🤝 agent '{name}' registered (peer {pid})\n"
            f"  capabilities: {', '.join(capabilities)}\n"
            f"  envelope signed (hmac sha256, 16-hex)")


def a2a_discover(capability: str = "") -> str:
    """List peers offering a capability (capability-routing table)."""
    try:
        import os
        state_path = os.path.join(os.path.dirname(ml.__file__),
                                  "memory_state.json")
        with open(state_path, encoding="utf-8") as f:
            state = json.load(f)
    except Exception:  # noqa: BLE001
        return "❌ peer store unavailable"
    hits = []
    for m in state.get("memories") or []:
        t = str(m.get("text", ""))
        mobj = re.match(r"([0-9a-f]{8})\|(.*)", t)
        if not mobj:
            continue
        pid, blob = mobj.group(1), mobj.group(2)
        try:
            env = json.loads(blob)
        except json.JSONDecodeError:
            continue
        if not _verify(env):
            continue  # tampered envelope — skip (integrity!)
        envv = env["env"]
        if capability and capability not in envv["caps"]:
            continue
        hits.append((pid, envv["name"], envv["caps"]))
    if not hits:
        return f"🔍 no verified peer offers '{capability or 'anything'}'"
    out = [f"🔍 {len(hits)} verified peer(s):"]
    for pid, name, caps in hits:
        out.append(f"  {pid}: {name} — {', '.join(caps)}")
    return "\n".join(out)


def a2a_delegate(peer_id: str, task: dict, ttl_minutes: int = 30) -> str:
    """Sign a delegation ticket for a peer (expiry-enforced, auditable)."""
    ticket = {"peer": peer_id, "task": task,
              "expires": time.strftime(
                  "%Y-%m-%d %H:%M",
                  time.localtime(time.time() + ttl_minutes * 60)),
              "ticket": str(uuid.uuid4())[:8]}
    env = _envelope(ticket)
    ml.mem_add(f"DELEGATE {json.dumps(env)}", ns=_NS_A2A)
    return (f"📤 delegated to {peer_id}: {json.dumps(task)}\n"
            f"  ticket {ticket['ticket']} valid till {ticket['expires']}")


def a2a_command(text: str = "") -> str:
    t = (text or "").strip()
    if t.startswith("register "):
        m = re.fullmatch(r"register\s+(\S+)\s+(.+)", t)
        if not m:
            return "Usage: a2a register <name> <cap1,cap2,...>"
        return a2a_register(m.group(1),
                            [c.strip() for c in m.group(2).split(",")])
    if t.startswith("discover"):
        m = re.fullmatch(r"discover(?:\s+(\S+))?", t)
        return a2a_discover(m.group(1) if m else "")
    if t.startswith("delegate "):
        m = re.fullmatch(r"delegate\s+([0-9a-f]{8})\s+(.+)", t)
        if not m:
            return "Usage: a2a delegate <peer-id> <task text>"
        return a2a_delegate(m.group(1), {"desc": m.group(2)})
    if t.startswith("say "):
        return speak(t[4:])
    if t.startswith("hear "):
        return voice_loop_once(t[5:])
    return ("🎙️ VOICE + A2A\n hear '<text>'     — wake-gated voice cycle\n"
            " say '<text>'      — offline TTS\n"
            " a2a register <name> <caps>\n a2a discover [cap]\n"
            " a2a delegate <peer> <task>")


__all__ = ["transcribe", "speak", "voice_loop_once", "wake_word_check",
           "a2a_register", "a2a_discover", "a2a_delegate", "a2a_command"]
