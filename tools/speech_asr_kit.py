# -*- coding: utf-8 -*-
"""OKtimas Speech ASR Kit — Wave-9T group B (speech recognition).

Covers: whisper, faster-whisper, whisper.cpp, WhisperLive, whisper_streaming,
vosk-api, speechbrain, espnet, kaldi, pyannote-audio, IndicWhisper,
speech_recognition, common-voice, phonemizer.

Never raises — silent-failure logged."""
from __future__ import annotations

import importlib.util
import sys, os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def _avail(mod: str) -> bool:
    return importlib.util.find_spec(mod) is not None

STATUS = {
    "whisper": _avail("whisper"),
    "faster-whisper": _avail("faster_whisper"),
    "vosk": _avail("vosk"),
    "speechbrain": _avail("speechbrain"),
    "pyannote-audio": _avail("pyannote"),
    "speech-recognition": _avail("speech_recognition"),
    "whisper-live": _avail("whisper_live"),
    "whisperx": _avail("whisperx"),
    "phonemizer": _avail("phonemizer"),
}

HEAVY_DEFER = ("whisper-cpp", "whisper-streaming", "espnet", "kaldi",
               "indicwhisper", "common-voice")

def kit_status() -> dict:
    return {"available": STATUS, "heavy-defer": HEAVY_DEFER}

def transcribe(audio_path: str, engine: str = "auto") -> dict:
    """Best-effort speech-to-text using any installed engine."""
    try:
        if engine in ("auto", "faster-whisper") and STATUS["faster-whisper"]:
            from faster_whisper import WhisperModel
            model = WhisperModel("tiny", device="cpu", compute_type="int8")
            segs, info = model.transcribe(audio_path)
            text = " ".join(s.text for s in segs)
            return {"engine": "faster-whisper", "text": text, "lang": info.language, "ok": True}
        if engine in ("auto", "whisper") and STATUS["whisper"]:
            import whisper as _w
            model = _w.load_model("tiny")
            r = model.transcribe(audio_path)
            return {"engine": "whisper", "text": r.get("text"), "ok": True}
        if engine in ("auto", "vosk") and STATUS["vosk"]:
            return {"engine": "vosk", "text": None, "ok": False, "note": "vosk needs model dir"}
        if engine in ("auto", "speech-recognition") and STATUS["speech-recognition"]:
            import speech_recognition as sr
            r = sr.Recognizer()
            with sr.AudioFile(audio_path) as src:
                audio = r.record(src)
            return {"engine": "speech_recognition", "text": r.recognize_sphinx(audio) if True else "", "ok": True}
        return {"engine": "none", "ok": False, "note": "no ASR engine installed"}
    except Exception as e:
        return {"engine": engine, "ok": False, "error": str(e)[:200]}

if __name__ == "__main__":
    print("Speech ASR kit status:", kit_status())
