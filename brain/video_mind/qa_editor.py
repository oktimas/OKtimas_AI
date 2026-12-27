"""Stage 10: build an ffmpeg edit plan (no file is modified)."""

from __future__ import annotations

import os
import shlex
from typing import Any, Dict, List


def _ffmpeg_exe() -> str:
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe() or "ffmpeg"
    except Exception:
        return "ffmpeg"


def trim_plan(path: str, start: float, end: float, out_path: str = "") -> Dict[str, Any]:
    """Return a re-encode-free trim command for review."""
    try:
        start = max(0.0, float(start))
        end = max(start, float(end))
    except (TypeError, ValueError):
        return {"ok": False, "error": "start/end must be numbers"}
    if not path or not os.path.isfile(path):
        return {"ok": False, "error": "file not found"}
    if end - start < 0.2:
        return {"ok": False, "error": "clip shorter than 0.2s"}
    out_path = out_path or os.path.splitext(path)[0] + f"_trim_{int(start)}_{int(end)}.mp4"
    exe = _ffmpeg_exe()
    cmd = [exe, "-y", "-ss", f"{start:.3f}", "-to", f"{end:.3f}", "-i", path,
           "-c", "copy", "-avoid_negative_ts", "make_zero", out_path]
    return {
        "ok": True,
        "command": " ".join(shlex.quote(c) for c in cmd),
        "argv": cmd,
        "output": out_path,
        "note": "plan only; OKTIMAS runs this only after explicit approval",
    }


def keep_scenes_plan(path: str, scenes: List[Dict[str, Any]], keep: List[int],
                     out_path: str = "") -> Dict[str, Any]:
    """Plan a concat of the selected scene ranges."""
    chosen = [s for s in scenes or [] if int(s.get("index", -1)) in set(keep)]
    if not chosen:
        return {"ok": False, "error": "no scenes selected"}
    parts = []
    for i, s in enumerate(chosen):
        start, end = float(s.get("start") or 0), float(s.get("end") or 0)
        if end > start:
            parts.append(trim_plan(path, start, end,
                                   out_path=os.path.join(os.path.dirname(path), f"_seg_{i}.mp4")))
    return {"ok": all(p.get("ok") for p in parts), "segments": parts,
            "note": "multi-step plan; each trim needs approval"}
