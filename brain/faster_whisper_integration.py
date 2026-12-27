"""Offline-first adapter for the optional, official faster-whisper package.

The upstream code is not vendored. Inference is limited to already-cached
local model weights; this module never downloads weights implicitly.

Kya milta hai:
  1. **Transcription** — fast audio to text with CTranslate2 backend
  2. **Translation** — fast audio to English translation
  3. **Language Detection** — fast auto-detect spoken language
  4. **VAD Filtering** — voice activity detection
  5. **Compute Types** — int8/float16/float32 quantization
  6. **Audit** — redacted audit rows (super_guard reuse)

Commands (`faster_whisper ...`):
    faster_whisper check | version | models
    faster_whisper transcribe <audio_path> [model] [language] [translate] [compute_type] [vad]
    faster_whisper detect <audio_path>
    faster_whisper benchmark <model> [compute_type]
    faster_whisper report [n] | stats | clean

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
__upstreams__ = ("https://github.com/SYSTRAN/faster-whisper.git",)
__upstream_copyright__ = "SYSTRAN (MIT)"

try:
    import yaml
except Exception:
    yaml = None

try:
    from faster_whisper import WhisperModel as _WhisperModel
except Exception as exc:
    _WhisperModel = None
    _FASTER_WHISPER_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"
else:
    _FASTER_WHISPER_IMPORT_ERROR = None

from brain.super_guard import AuditLog  # noqa: E402 (reuse)

_HERE = Path(__file__).resolve().parent
_DATA_DIR = _HERE / "data"
_DEFAULT_STATE = _DATA_DIR / "faster_whisper_state.json"
_DEFAULT_AUDIT = _DATA_DIR / "faster_whisper_audit.jsonl"

FASTER_WHISPER_MODELS = {
    "tiny": {"params": 39_000_000, "size": "~75 MB", "langs": 99},
    "base": {"params": 74_000_000, "size": "~142 MB", "langs": 99},
    "small": {"params": 244_000_000, "size": "~466 MB", "langs": 99},
    "medium": {"params": 769_000_000, "size": "~1.5 GB", "langs": 99},
    "large-v1": {"params": 1_550_000_000, "size": "~3 GB", "langs": 99},
    "large-v2": {"params": 1_550_000_000, "size": "~3 GB", "langs": 99},
    "large-v3": {"params": 1_550_000_000, "size": "~3 GB", "langs": 99},
    "distil-large-v2": {"params": 756_000_000, "size": "~1.5 GB", "langs": 99},
    "distil-medium.en": {"params": 394_000_000, "size": "~760 MB", "langs": 1},
}

COMPUTE_TYPES = ["int8", "int8_float16", "float16", "float32"]
SUPPORTED_LANGS = [
    "en", "zh", "de", "es", "ru", "ko", "fr", "ja", "pt", "tr",
    "pl", "ca", "nl", "ar", "sv", "it", "id", "hi", "fi", "vi",
    "he", "uk", "el", "ms", "cs", "ro", "da", "hu", "ta", "no",
    "th", "ur", "hr", "bg", "lt", "la", "mi", "ml", "cy", "sk",
    "te", "fa", "lv", "bn", "sr", "az", "sl", "kn", "et", "mk",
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
    return {"transcriptions": [], "detections": [], "benchmarks": [], "audit_count": 0}


def _save_state(state: Dict[str, Any]) -> None:
    _DATA_DIR.mkdir(parents=True, exist_ok=True)
    state["audit_count"] = state.get("audit_count", 0) + 1
    _DEFAULT_STATE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def is_faster_whisper_available() -> bool:
    return _WhisperModel is not None


def _audio_file(audio_path: str) -> Path:
    path = Path(audio_path).expanduser()
    if not path.is_file():
        raise FileNotFoundError(f"Audio file not found: {path}")
    return path.resolve()


def _load_local_model(model: str, compute_type: str):
    if _WhisperModel is None:
        detail = (
            f" Import failed: {_FASTER_WHISPER_IMPORT_ERROR}"
            if _FASTER_WHISPER_IMPORT_ERROR else ""
        )
        raise RuntimeError(
            "faster-whisper is unavailable; install the optional "
            "`faster-whisper` extra." + detail
        )
    if model not in FASTER_WHISPER_MODELS:
        raise ValueError(f"Unknown model: {model}")
    return _WhisperModel(
        model,
        device="auto",
        compute_type=compute_type,
        local_files_only=True,
    )


def faster_whisper_transcribe(
    audio_path: str,
    model: str = "base",
    language: Optional[str] = None,
    translate: bool = False,
    compute_type: str = "int8",
    vad_filter: bool = True,
) -> Dict[str, Any]:
    """Run real Faster-Whisper inference, restricted to cached local models."""
    audio = _audio_file(audio_path)
    if compute_type not in COMPUTE_TYPES:
        raise ValueError(f"Invalid compute_type: {compute_type}")
    if language and language not in SUPPORTED_LANGS:
        raise ValueError(f"Unsupported language: {language}")
    loaded_model = _load_local_model(model, compute_type)
    segment_iter, info = loaded_model.transcribe(
        str(audio),
        task="translate" if translate else "transcribe",
        language=language,
        vad_filter=vad_filter,
    )
    segments = []
    for index, segment in enumerate(segment_iter):
        segments.append(
            {
                "id": index,
                "start": float(segment.start),
                "end": float(segment.end),
                "text": str(segment.text),
                "avg_logprob": float(segment.avg_logprob),
                "compression_ratio": float(segment.compression_ratio),
                "no_speech_prob": float(segment.no_speech_prob),
            }
        )
    detected_lang = info.language
    result = {
        "audio": str(audio),
        "model": model,
        "language": detected_lang,
        "translate": translate,
        "compute_type": compute_type,
        "vad_filter": vad_filter,
        "duration": float(info.duration),
        "segments": segments,
        "text": "".join(segment["text"] for segment in segments).strip(),
    }
    state = _load_state()
    state["transcriptions"].append(
        {
            "audio": audio.name,
            "model": model,
            "lang": detected_lang,
            "compute_type": compute_type,
            "ts": _now(),
        }
    )
    _save_state(state)
    _audit(
        "transcribe",
        {"audio": audio.name, "model": model, "language": language, "translate": translate},
        "ok",
        {"segments": len(segments), "lang": detected_lang},
    )
    return result


def faster_whisper_detect(audio_path: str) -> Dict[str, Any]:
    """Detect language using model output, without inventing probabilities."""
    audio = _audio_file(audio_path)
    model = _load_local_model("base", "int8")
    segments, info = model.transcribe(str(audio), task="transcribe", vad_filter=True)
    next(iter(segments), None)
    detected = info.language
    if not detected:
        raise RuntimeError("Faster-Whisper did not return a detected language")
    result = {"audio": str(audio), "detected_language": detected}
    state = _load_state()
    state["detections"].append({"audio": audio.name, "lang": detected, "ts": _now()})
    _save_state(state)
    _audit("detect", {"audio": audio.name}, "ok", result)
    return result


def faster_whisper_benchmark(
    model: str, compute_type: str = "int8", audio_path: str = ""
) -> Dict[str, Any]:
    """Measure real inference time on a caller-supplied local audio file."""
    audio = _audio_file(audio_path)
    if compute_type not in COMPUTE_TYPES:
        raise ValueError(f"Invalid compute_type: {compute_type}")
    loaded_model = _load_local_model(model, compute_type)
    started = time.perf_counter()
    segments, info = loaded_model.transcribe(str(audio), task="transcribe")
    segment_count = sum(1 for _ in segments)
    elapsed = time.perf_counter() - started
    duration = float(info.duration)
    if duration <= 0:
        raise RuntimeError("Faster-Whisper returned a non-positive audio duration")
    result = {
        "model": model,
        "compute_type": compute_type,
        "audio_duration_seconds": duration,
        "inference_seconds": elapsed,
        "real_time_factor": elapsed / duration,
        "segments": segment_count,
    }
    state = _load_state()
    state["benchmarks"].append({**result, "ts": _now()})
    _save_state(state)
    _audit("benchmark", {"model": model, "compute_type": compute_type, "audio": audio.name}, "ok", result)
    return result


def faster_whisper_get_info() -> Dict[str, Any]:
    return {
        "name": "faster-whisper",
        "repo": "https://github.com/SYSTRAN/faster-whisper",
        "license": "MIT",
        "available": is_faster_whisper_available(),
        "load_error": _FASTER_WHISPER_IMPORT_ERROR,
        "model_downloads": "disabled; models must already be cached locally",
        "capabilities": ["transcribe", "detect", "benchmark"],
    }


def faster_whisper_tool(
    op: str = "info",
    audio_path: str = "",
    model: str = "base",
    language: Optional[str] = None,
    translate: bool = False,
    compute_type: str = "int8",
    vad_filter: bool = True,
) -> Dict[str, Any]:
    if op == "info":
        return faster_whisper_get_info()
    if op == "transcribe":
        return faster_whisper_transcribe(
            audio_path, model, language, translate, compute_type, vad_filter
        )
    if op == "detect":
        return faster_whisper_detect(audio_path)
    if op == "benchmark":
        return faster_whisper_benchmark(model, compute_type, audio_path)
    raise ValueError("op must be one of: info, transcribe, detect, benchmark")


# ============================================================
# Dispatch / CLI
# ============================================================

def _dispatch(cmd: str, **kwargs) -> Dict[str, Any]:
    state = _load_state()
    
    if cmd == "check":
        return {"ok": True, "version": __version__, "transcriptions": len(state.get("transcriptions", [])), "detections": len(state.get("detections", [])), "benchmarks": len(state.get("benchmarks", []))}
    if cmd == "version":
        return {"version": __version__}
    if cmd == "models":
        return {"models": FASTER_WHISPER_MODELS, "compute_types": COMPUTE_TYPES}
    if cmd == "transcribe":
        return faster_whisper_transcribe(
            kwargs.get("audio", ""),
            kwargs.get("model", "base"),
            kwargs.get("language"),
            kwargs.get("translate", "false").lower() == "true",
            kwargs.get("compute_type", "int8"),
            kwargs.get("vad", "true").lower() == "true",
        )
    if cmd == "detect":
        return faster_whisper_detect(kwargs.get("audio", ""))
    if cmd == "benchmark":
        return faster_whisper_benchmark(kwargs.get("model", ""), kwargs.get("compute_type", "int8"))
    if cmd == "report":
        n = int(kwargs.get("n", 10))
        return {
            "recent": {
                "transcriptions": state.get("transcriptions", [])[-n:],
                "detections": state.get("detections", [])[-n:],
                "benchmarks": state.get("benchmarks", [])[-n:],
            }
        }
    if cmd == "stats":
        models_used = {}
        compute_used = {}
        langs_used = {}
        for t in state.get("transcriptions", []):
            models_used[t.get("model", "")] = models_used.get(t.get("model", ""), 0) + 1
            compute_used[t.get("compute_type", "")] = compute_used.get(t.get("compute_type", ""), 0) + 1
            langs_used[t.get("lang", "")] = langs_used.get(t.get("lang", ""), 0) + 1
        return {
            "transcriptions": len(state.get("transcriptions", [])),
            "detections": len(state.get("detections", [])),
            "benchmarks": len(state.get("benchmarks", [])),
            "by_model": models_used,
            "by_compute": compute_used,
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
        print("Usage: python -m brain.faster_whisper_integration <cmd> [args...]")
        sys.exit(1)
    cmd = sys.argv[1]
    kwargs = {}
    for arg in sys.argv[2:]:
        if "=" in arg:
            k, v = arg.split("=", 1)
            kwargs[k] = v
    result = _dispatch(cmd, **kwargs)
    print(json.dumps(result, ensure_ascii=False, indent=2))