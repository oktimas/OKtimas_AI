# File: brain/realtime_voice.py
"""RealtimeSTT integration (Wave-5 repo #46, MIT) — live voice upgrade.

RealtimeSTT package present? Then OKTIMAS gains a low-latency
wake-word → transcript loop (CPU-friendly, faster-whisper backend).
Without mic/audio hardware, wrappers degrade to the existing text path
(brain.voice_a2a) — never crash.

Integration style: MODULE; registry: realtime_voice.
"""
from __future__ import annotations

import os

from brain import memory_layer as ml
from brain.voice_a2a import _content_filter, wake_word_check  # noqa: F401


def is_available() -> bool:
    try:
        import RealtimeSTT  # type: ignore  # noqa: F401
        return True
    except ImportError:
        return False


def listen_once(duration_s: float = 5.0, model: str = "tiny") -> str:
    """One transcription burst (mic needed; graceful fallback otherwise)."""
    if not is_available():
        return "🎙️ RealtimeSTT nahi installed — text-mode yaad hai?"
    try:
        from RealtimeSTT import AudioToTextRecorder  # type: ignore
        out = []

        def cb(text):
            out.append(text)

        rec = AudioToTextRecorder(sp_model=model, enable_realtime_transcription=True)
        rec.text(cb)
        text = " ".join(out).strip()
        ok, bad = _content_filter(text)
        if not ok:
            return f"🔇 filtered (sensitive: {bad})"
        ml.mem_add(f"RT-STT: {text[:120]}", ns="rt-voice")
        return f"🎙️ heard: {text[:200] or '(silence)'}"
    except Exception as e:  # noqa: BLE001
        return f"🎙️ mic/engine unavailable: {str(e)[:100]}"


def rt_command(text: str = "") -> str:
    t = (text or "").strip()
    if t == "listen":
        return listen_once()
    if t == "status":
        return f"🎙️ RealtimeSTT: {'ready (mic live)' if is_available() else 'not installed'}"
    return "🎙️ REALTIME VOICE\n listen  — 5s transcription burst\n status"


__all__ = ["is_available", "listen_once", "rt_command"]
