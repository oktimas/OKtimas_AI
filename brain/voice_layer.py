"""OKTIMAS Voice Layer — brain/voice_layer.py

Feature patterns implemented:
  livekit/agents        -> VoicePipelineAgent: vad, turn_detect, stt, llm, tts stages
  pipecat-ai/pipecat    -> pipeline service architecture, turn detection
  pipecat-ai/pipecat-fl -> dialog flows (flow name -> steps)
  snakers4/silero-vad   -> energy-based VAD threshold
  pipecat-ai/smart-turn -> turn complete = silence duration >= threshold
  openai/whisper, faster-whisper, whisper.cpp -> STT engine registry
  hexgrad/kokoro, piper, coqui-TTS           -> TTS engine registry
  xiph/rnnoise          -> noise gate idea (energy floor)
"""
import json
import time
from pathlib import Path

from config import Config

STATE_FILE = str(Path(__file__).resolve().parent.parent / "data" / "voice_layer.json")

DEFAULT_SILENCE_MS = 700          # smart-turn style endpointing
MIN_SILENCE_MS, MAX_SILENCE_MS = 150, 5000

# VAD: RMS energy threshold (silero uses model; we use a fast heuristic)
VAD_ENERGY_THRESHOLD = 800

# STT engines (whisper family)
STT_ENGINES = {
    "whisper": "openai/whisper — base quality, GPU friendly",
    "faster-whisper": "SYSTRAN/faster-whisper — CTranslate2, 4x faster",
    "whisper.cpp": "ggml-org/whisper.cpp — CPU, no Python deps",
    "whisperX": "m-bain/whisperX — word-level timestamps + diarization",
}

# TTS engines (kokoro / piper / coqui family)
TTS_ENGINES = {
    "kokoro": "hexgrad/kokoro — 82M params, high quality",
    "kokoro-onnx": "thewh1teagle/kokoro-onnx — ONNX runtime, fast",
    "piper": "rhasspy/piper — lightweight, offline, neural",
    "coqui": "coqui-ai/TTS — many voices, XTTS clone",
}

# Pipeline stages — livekit VoicePipelineAgent order
PIPELINE_STAGES = ["vad", "turn_detect", "stt", "brain", "tts", "playback"]


def _load():
    try:
        return json.loads(Path(STATE_FILE).read_text(encoding="utf-8"))
    except Exception:
        return {"silence_ms": DEFAULT_SILENCE_MS, "agent_running": False,
                "flows": {}, "events": []}


def _save(state):
    Path(STATE_FILE).parent.mkdir(parents=True, exist_ok=True)
    Path(STATE_FILE).write_text(json.dumps(state, indent=2), encoding="utf-8")


def _log_event(event, detail=""):
    state = _load()
    state.setdefault("events", []).append(
        {"event": event, "detail": detail, "ts": time.time()})
    state["events"] = state["events"][-50:]
    _save(state)


# ── VAD (silero pattern) ─────────────────────────────────────────────
def is_speech_energy(samples):
    """Energy-based VAD — True if samples look like speech."""
    if not samples:
        return False
    rms = (sum(s * s for s in samples) / len(samples)) ** 0.5
    return rms > VAD_ENERGY_THRESHOLD


def set_silence(ms):
    """smart-turn endpointing threshold set karo."""
    try:
        ms = int(ms)
    except (TypeError, ValueError):
        return "❌ Silence ms number hona chahiye"
    if not MIN_SILENCE_MS <= ms <= MAX_SILENCE_MS:
        return f"❌ Silence {MIN_SILENCE_MS}-{MAX_SILENCE_MS}ms ke beech rakho"
    state = _load()
    state["silence_ms"] = ms
    _save(state)
    _log_event("silence_set", str(ms))
    return f"✅ Turn-detect silence threshold set: {ms}ms"


def turn_status(silence_so_far_ms):
    """smart-turn logic: enough silence = turn complete."""
    threshold = _load().get("silence_ms", DEFAULT_SILENCE_MS)
    if silence_so_far_ms >= threshold:
        return f"YES — turn complete ({silence_so_far_ms}ms ≥ {threshold}ms)"
    return f"NO — user still speaking ({silence_so_far_ms}ms < {threshold}ms)"


# ── Pipeline view (livekit agents pattern) ───────────────────────────
def pipeline_view():
    cfg = {"tts_engine": getattr(Config, "TTS_ENGINE", "kokoro-onnx")}
    lines = [
        "🎙️ OKTIMAS VOICE PIPELINE (livekit/pipecat architecture):",
        "",
        "  1. vad — silero pattern: is_speech_energy() — noise gate",
        "  2. turn_detect — smart-turn: turn_status(silence_ms) — endpointing",
        "  3. stt — whisper / faster-whisper / whisper.cpp / whisperX",
        "  4. brain — OKTIMAS brain handle_command()",
        "  5. tts — TTS engine: " + cfg.get("tts_engine", "kokoro-onnx"),
        "  6. playback — communication.voice_stream_engine",
    ]
    return "\n".join(lines)


# ── Agent toggle ─────────────────────────────────────────────────────
def agent_toggle(start):
    state = _load()
    if start:
        state["agent_running"] = True
        _save(state)
        _log_event("agent_start")
        return "🎙️ Voice agent ARMED — mic listening, VAD + smart-turn active"
    state["agent_running"] = False
    _save(state)
    _log_event("agent_stop")
    return "🛑 Voice agent stopped"


# ── Speak (routes to TTS engine) ─────────────────────────────────────
def speak(text):
    """Agent ka jawab TTS engine se bolo."""
    if not text or not str(text).strip():
        return "❌ Speak ke liye text chahiye"
    try:
        from communication.voice_stream_engine import speak_realtime
        result = speak_realtime(str(text).strip())
        _log_event("speak", str(text).strip()[:50])
        return f"🔊 {result}"
    except Exception as e:
        return f"❌ TTS failed: {e}"


# ── Dialog flows (pipecat-flows pattern) ─────────────────────────────
def flow_add(name, steps_str):
    """pipecat-flows: flow name -> ordered steps."""
    if not name or not str(name).strip():
        return "❌ Flow name chahiye"
    if not steps_str or not str(steps_str).strip():
        return "❌ Flow steps chahiye (comma separated)"
    state = _load()
    state.setdefault("flows", {})[str(name).strip()] = [
        s.strip() for s in str(steps_str).split(",") if s.strip()]
    _save(state)
    _log_event("flow_add", name)
    return f"✅ Flow '{name}' saved — {len(state['flows'][name])} steps"


def flows_list():
    state = _load()
    flows = state.get("flows", {})
    if not flows:
        return "Koi dialog flow nahi — 'voice flow add' use karo"
    lines = ["📜 Dialog flows (pipecat-flows pattern):"]
    for name, steps in flows.items():
        lines.append(f"  • {name}: " + " → ".join(steps))
    return "\n".join(lines)


# ── Dispatcher ───────────────────────────────────────────────────────
def handle_voice_command(cmd):
    """voice:* subcommands — None return karo agar voice command nahi."""
    if not cmd or not cmd.startswith("voice "):
        return None
    part = cmd[6:].strip()

    if part == "pipeline":
        return pipeline_view()
    if part == "status":
        state = _load()
        return (f"🎙️ Voice agent: {'ARMED' if state['agent_running'] else 'stopped'}\n"
                f"  Turn-detect silence: {state.get('silence_ms', DEFAULT_SILENCE_MS)}ms\n"
                f"  Flows: {len(state.get('flows', {}))}")
    if part.startswith("agent") and not (part.startswith("agent start")
                                         or part.startswith("agent stop")):
        return ("? sub-command chahiye — usage: "
                "voice agent start | voice agent stop")
    if part == "agent start":
        return agent_toggle(True)
    if part == "agent stop":
        return agent_toggle(False)
    if part.startswith("silence "):
        return set_silence(part[8:].strip())
    if part.startswith("speak "):
        return speak(part[6:])
    if part.startswith("flow add "):
        rest = part[9:]
        name, _, steps = rest.partition(" ")
        return flow_add(name, steps)
    if part == "flow list":
        return flows_list()

    return ("voice commands: pipeline | status | agent start | agent stop | "
            "silence <ms> | speak <text> | flow add <name> <steps> | flow list")
