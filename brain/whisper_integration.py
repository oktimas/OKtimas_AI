"""Offline-first adapter for the optional, official OpenAI Whisper package.

The upstream code is not vendored. Inference uses only already-cached local
model weights; this module never downloads weights implicitly.

Kya milta hai:
  1. **Transcription** — audio to text with language detection
  2. **Translation** — audio to English translation
  3. **Language Detection** — auto-detect spoken language
  4. **Timestamps** — segment-level timestamps
  5. **Model Management** — tiny/base/small/medium/large models
  6. **Audit** — redacted audit rows (super_guard reuse)

Commands (`whisper ...`):
    whisper check | version | models
    whisper transcribe <audio_path> [model] [language] [translate]
    whisper detect <audio_path>
    whisper report [n] | stats | clean

Audio processing is local. State records only the audio basename and
transcription metadata, not transcript text or the full local path.
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

__version__ = "1.0.0-oktimas-port"
__license__ = "MIT"
__upstreams__ = ("https://github.com/openai/whisper.git",)
__upstream_copyright__ = "OpenAI (MIT)"

try:
    import yaml
except Exception:
    yaml = None

try:
    import whisper as _whisper
except Exception as exc:
    _whisper = None
    _WHISPER_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"
else:
    _WHISPER_IMPORT_ERROR = None

from brain.super_guard import AuditLog  # noqa: E402 (reuse)

_HERE = Path(__file__).resolve().parent
_DATA_DIR = _HERE / "data"
_DEFAULT_STATE = _DATA_DIR / "whisper_state.json"
_DEFAULT_AUDIT = _DATA_DIR / "whisper_audit.jsonl"

WHISPER_MODELS = {
    "tiny": {"params": 39_000_000, "vram": "~1 GB", "speed": "~32x", "languages": 99},
    "base": {"params": 74_000_000, "vram": "~1 GB", "speed": "~16x", "languages": 99},
    "small": {"params": 244_000_000, "vram": "~2 GB", "speed": "~6x", "languages": 99},
    "medium": {"params": 769_000_000, "vram": "~5 GB", "speed": "~2x", "languages": 99},
    "large": {"params": 1_550_000_000, "vram": "~10 GB", "speed": "1x", "languages": 99},
    "large-v2": {"params": 1_550_000_000, "vram": "~10 GB", "speed": "1x", "languages": 99},
    "large-v3": {"params": 1_550_000_000, "vram": "~10 GB", "speed": "1x", "languages": 99},
}

SUPPORTED_LANGS = [
    "en", "zh", "de", "es", "ru", "ko", "fr", "ja", "pt", "tr",
    "pl", "ca", "nl", "ar", "sv", "it", "id", "hi", "fi", "vi",
    "he", "uk", "el", "ms", "cs", "ro", "da", "hu", "ta", "no",
    "th", "ur", "hr", "bg", "lt", "la", "mi", "ml", "cy", "sk",
    "te", "fa", "lv", "bn", "sr", "az", "sl", "kn", "et", "mk",
    "br", "eu", "is", "hy", "ne", "mn", "bs", "kk", "sq", "sw",
    "gl", "mr", "pa", "si", "km", "sn", "yo", "so", "af", "oc",
    "ka", "be", "tg", "sd", "gu", "am", "yi", "lo", "uz", "fo",
    "ht", "ps", "tk", "nn", "mt", "sa", "lb", "my", "bo", "tl",
    "mg", "as", "tt", "haw", "ln", "ha", "ba", "jw", "su",
]


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _audit(op: str, args: Dict[str, Any], status: str, result: Optional[Dict] = None) -> None:
    try:
        AuditLog(str(_DEFAULT_AUDIT)).append({
            "ts": _now(),
            "op": op,
            "args": args,
            "status": status,
            "result": result,
        })
    except Exception:
        pass


def _load_state() -> Dict[str, Any]:
    if _DEFAULT_STATE.exists():
        try:
            return json.loads(_DEFAULT_STATE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"transcriptions": [], "detections": [], "audit_count": 0}


def _save_state(state: Dict[str, Any]) -> None:
    _DATA_DIR.mkdir(parents=True, exist_ok=True)
    state["audit_count"] = state.get("audit_count", 0) + 1
    _DEFAULT_STATE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def _audio_file(audio_path: str) -> Path:
    path = Path(audio_path).expanduser()
    if not path.is_file():
        raise FileNotFoundError(f"Audio file not found: {path}")
    return path.resolve()


def _load_local_model(model: str):
    if _whisper is None:
        detail = f" Import failed: {_WHISPER_IMPORT_ERROR}" if _WHISPER_IMPORT_ERROR else ""
        raise RuntimeError("Whisper is unavailable; install the optional `whisper` extra." + detail)
    if model not in WHISPER_MODELS:
        raise ValueError(f"Unknown model: {model}")
    cache_dir = Path(os.environ.get("OKTIMAS_WHISPER_MODEL_DIR", Path.home() / ".cache" / "whisper"))
    cached_model = cache_dir / f"{model}.pt"
    if not cached_model.is_file():
        raise FileNotFoundError(
            f"Whisper model {model!r} is not cached at {cached_model}; "
            "download it separately after approval to avoid implicit network access."
        )
    return _whisper.load_model(model, download_root=str(cache_dir))


def whisper_transcribe(audio_path: str, model: str = "base", language: Optional[str] = None, translate: bool = False) -> Dict[str, Any]:
    """Run a real local Whisper transcription using a previously cached model."""
    audio = _audio_file(audio_path)
    if language and language not in SUPPORTED_LANGS:
        raise ValueError(f"Unsupported language: {language}")
    loaded_model = _load_local_model(model)
    result = loaded_model.transcribe(
        str(audio),
        task="translate" if translate else "transcribe",
        language=language,
    )
    detected_lang = result.get("language")
    segments = [
        {
            "id": int(segment["id"]),
            "start": float(segment["start"]),
            "end": float(segment["end"]),
            "text": str(segment["text"]),
        }
        for segment in result.get("segments", [])
    ]
    output = {
        "audio": str(audio),
        "model": model,
        "language": detected_lang,
        "translate": translate,
        "duration": max((segment["end"] for segment in segments), default=0.0),
        "segments": segments,
        "text": str(result.get("text", "")),
    }
    state = _load_state()
    state["transcriptions"].append(
        {"audio": audio.name, "model": model, "lang": detected_lang, "ts": _now()}
    )
    _save_state(state)
    _audit(
        "transcribe",
        {"audio": audio.name, "model": model, "language": language, "translate": translate},
        "ok",
        {"segments": len(segments), "lang": detected_lang},
    )
    return output


def whisper_detect(audio_path: str) -> Dict[str, Any]:
    """Detect language from actual model output; does not invent probabilities."""
    audio = _audio_file(audio_path)
    result = _load_local_model("base").transcribe(str(audio), task="transcribe")
    detected = result.get("language")
    if not detected:
        raise RuntimeError("Whisper did not return a detected language")
    output = {"audio": str(audio), "detected_language": detected}
    state = _load_state()
    state["detections"].append({"audio": audio.name, "lang": detected, "ts": _now()})
    _save_state(state)
    _audit("detect", {"audio": audio.name}, "ok", output)
    return output


def is_whisper_available() -> bool:
    return _whisper is not None


def whisper_get_info() -> Dict[str, Any]:
    return {
        "name": "OpenAI Whisper",
        "repo": "https://github.com/openai/whisper",
        "license": "MIT",
        "available": is_whisper_available(),
        "load_error": _WHISPER_IMPORT_ERROR,
        "model_downloads": "disabled; models must already be cached locally",
        "capabilities": ["transcribe", "detect"],
    }


def whisper_tool(
    op: str = "info",
    audio_path: str = "",
    model: str = "base",
    language: Optional[str] = None,
    translate: bool = False,
) -> Dict[str, Any]:
    if op == "info":
        return whisper_get_info()
    if op == "transcribe":
        return whisper_transcribe(audio_path, model, language, translate)
    if op == "detect":
        return whisper_detect(audio_path)
    raise ValueError("op must be one of: info, transcribe, detect")


# ============================================================
# Dispatch / CLI
# ============================================================

def _dispatch(cmd: str, **kwargs) -> Dict[str, Any]:
    state = _load_state()
    
    if cmd == "check":
        return {"ok": True, "version": __version__, "transcriptions": len(state.get("transcriptions", [])), "detections": len(state.get("detections", []))}
    if cmd == "version":
        return {"version": __version__}
    if cmd == "models":
        return {"models": WHISPER_MODELS}
    if cmd == "transcribe":
        return whisper_transcribe(
            kwargs.get("audio", ""),
            kwargs.get("model", "base"),
            kwargs.get("language"),
            kwargs.get("translate", "false").lower() == "true",
        )
    if cmd == "detect":
        return whisper_detect(kwargs.get("audio", ""))
    if cmd == "report":
        n = int(kwargs.get("n", 10))
        return {
            "recent": {
                "transcriptions": state.get("transcriptions", [])[-n:],
                "detections": state.get("detections", [])[-n:],
            }
        }
    if cmd == "stats":
        models_used = {}
        langs_used = {}
        for t in state.get("transcriptions", []):
            models_used[t.get("model", "")] = models_used.get(t.get("model", ""), 0) + 1
            langs_used[t.get("lang", "")] = langs_used.get(t.get("lang", ""), 0) + 1
        return {
            "transcriptions": len(state.get("transcriptions", [])),
            "detections": len(state.get("detections", [])),
            "by_model": models_used,
            "by_language": langs_used,
        }
    if cmd == "clean":
        if kwargs.get("confirm"):
            _DEFAULT_STATE.unlink(missing_ok=True)
            _DEFAULT_AUDIT.unlink(missing_ok=True)
            return {"cleaned": True}
        return {"error": "confirm required"}
    
    return {"error": f"unknown command: {cmd}"}


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python -m brain.whisper_integration <cmd> [args...]")
        sys.exit(1)
    cmd = sys.argv[1]
    kwargs = {}
    for arg in sys.argv[2:]:
        if "=" in arg:
            k, v = arg.split("=", 1)
            kwargs[k] = v
    result = _dispatch(cmd, **kwargs)
    print(json.dumps(result, ensure_ascii=False, indent=2))