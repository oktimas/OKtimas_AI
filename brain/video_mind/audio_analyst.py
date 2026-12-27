"""Stage 6: audio track analysis (presence, loudness, silence spans)."""

from __future__ import annotations

import os
import re
import subprocess
from typing import Any, Dict, List


def _ffmpeg_exe():
    try:
        import imageio_ffmpeg
        exe = imageio_ffmpeg.get_ffmpeg_exe()
        return exe if exe and os.path.exists(exe) else None
    except Exception:
        return None


def analyze(path: str, silence_db: int = -35, min_silence: float = 1.0) -> Dict[str, Any]:
    """Detect silence spans with ffmpeg's silencedetect filter."""
    out: Dict[str, Any] = {"ok": False, "has_audio": False, "silences": [], "silence_seconds": 0.0}
    if not os.path.isfile(path):
        out["error"] = "file not found"
        return out
    exe = _ffmpeg_exe()
    if not exe:
        out["note"] = "ffmpeg unavailable (install imageio-ffmpeg)"
        return out
    try:
        proc = subprocess.run(
            [exe, "-hide_banner", "-i", path, "-af",
             f"silencedetect=noise={silence_db}dB:d={min_silence}", "-f", "null", "-"],
            capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=120,
        )
    except (OSError, subprocess.SubprocessError) as e:
        out["error"] = type(e).__name__
        return out

    err = proc.stderr or ""
    out["has_audio"] = bool(re.search(r"Stream #\d+:\d+.*Audio:", err))
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    spans: List[Dict[str, float]] = []
    for i, s in enumerate(starts):
        e = ends[i] if i < len(ends) else s
        if e > s:
            spans.append({"start": round(s, 2), "end": round(e, 2), "seconds": round(e - s, 2)})
    out["silences"] = spans
    out["silence_seconds"] = round(sum(x["seconds"] for x in spans), 2)
    out["ok"] = out["has_audio"]
    return out
