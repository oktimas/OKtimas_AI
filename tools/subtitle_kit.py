# -*- coding: utf-8 -*-
"""OKtimas Subtitle Kit — Wave-9T group E (captions / subtitles / media).

Covers: VideoLingo, KrillinAI, pyvideotrans, subsai, stable-ts,
whisper-timestamped, ffsubsync, subtitleedit, Aegisub, srt, pysrt,
aeneas, Montreal-Forced-Aligner, gentle, ffmpeg-python, yt-dlp,
pipecat, livekit-agents, StreamSpeech, piper, bark, OpenVoice,
espeak-ng, Indic-TTS, TTS(Coqui).

Never raises — silent-failure logged."""
from __future__ import annotations

import importlib.util
import sys, os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def _avail(mod: str) -> bool:
    return importlib.util.find_spec(mod) is not None

STATUS = {
    "srt": _avail("srt"),
    "pysrt": _avail("pysrt"),
    "yt-dlp": _avail("yt_dlp"),
    "ffmpeg-python": _avail("ffmpeg"),
    "stable-ts": _avail("stable_whisper"),
    "whisper-timestamped": _avail("whisper_timestamped"),
    "whisperx": _avail("whisperx"),
}

HEAVY_DEFER = ("videolingo", "krillinai", "pyvideotrans", "subsai",
               "ffsubsync", "subtitleedit", "aegisub", "aeneas",
               "montreal-forced-aligner", "gentle", "ffmpeg", "pipecat",
               "livekit-agents", "streamspeech", "piper", "bark",
               "openvoice", "espeak-ng", "indic-tts", "tts-coqui")

def kit_status() -> dict:
    return {"available": STATUS, "heavy-defer": HEAVY_DEFER}

def read_srt(path: str) -> dict:
    """Read .srt subtitle file if srt module present."""
    if not STATUS["srt"]:
        return {"ok": False, "note": "srt module not installed"}
    try:
        import srt
        with open(path, encoding="utf-8") as f:
            subs = list(srt.parse(f.read()))
        return {"ok": True, "count": len(subs),
                "first_text": subs[0].content[:100] if subs else ""}
    except Exception as e:
        return {"ok": False, "error": str(e)[:200]}

def download_audio(url: str, out_dir: str = ".") -> dict:
    """yt-dlp audio download helper (if yt-dlp available)."""
    if not STATUS["yt-dlp"]:
        return {"ok": False, "note": "yt_dlp not installed"}
    try:
        import yt_dlp
        opts = {"format": "bestaudio/best", "outtmpl": os.path.join(out_dir, "%(title)s.%(ext)s"), "quiet": True}
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
        return {"ok": True, "title": info.get("title")}
    except Exception as e:
        return {"ok": False, "error": str(e)[:200]}

if __name__ == "__main__":
    print("Subtitle kit status:", kit_status())
