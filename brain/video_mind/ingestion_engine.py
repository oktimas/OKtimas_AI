"""Stage 1: read container metadata without decoding the whole file."""

from __future__ import annotations

import json
import os
import re
import subprocess
from typing import Any, Dict, Optional

from brain.video_mind.architecture import VideoMeta


def _ffmpeg_exe() -> Optional[str]:
    try:
        import imageio_ffmpeg
        exe = imageio_ffmpeg.get_ffmpeg_exe()
        return exe if exe and os.path.exists(exe) else None
    except Exception:
        return None


def _probe_ffmpeg(path: str) -> Dict[str, Any]:
    exe = _ffmpeg_exe()
    if not exe:
        return {}
    try:
        proc = subprocess.run(
            [exe, "-hide_banner", "-i", path],
            capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=30,
        )
    except (OSError, subprocess.SubprocessError):
        return {}
    err = proc.stderr or ""
    out: Dict[str, Any] = {}
    m = re.search(r"Duration: (\d+):(\d+):(\d+(?:\.\d+)?)", err)
    if m:
        out["duration"] = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
    m = re.search(r"Stream #\d+:\d+.*Video: (\w+).*?(\d{2,5})x(\d{2,5})", err)
    if m:
        out["codec"] = m.group(1)
        out["width"] = int(m.group(2))
        out["height"] = int(m.group(3))
    m = re.search(r"(\d+(?:\.\d+)?) fps", err)
    if m:
        out["fps"] = float(m.group(1))
    out["has_audio"] = bool(re.search(r"Stream #\d+:\d+.*Audio:", err))
    return out


def _probe_cv2(path: str) -> Dict[str, Any]:
    try:
        import cv2
    except Exception:
        return {}
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        return {}
    try:
        fps = float(cap.get(cv2.CAP_PROP_FPS) or 0.0)
        frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
        return {
            "fps": fps, "frames": frames, "width": width, "height": height,
            "duration": (frames / fps) if fps else 0.0,
        }
    finally:
        cap.release()


def probe(path: str) -> Dict[str, Any]:
    """Return a VideoMeta-compatible dict. Never raises on bad input."""
    meta = VideoMeta(path=str(path or ""), ok=False)
    if not path or not os.path.isfile(path):
        meta.problems.append("file not found")
        return meta.__dict__

    meta.bytes = os.path.getsize(path)
    data: Dict[str, Any] = {}
    cv = _probe_cv2(path)
    ff = _probe_ffmpeg(path)
    for src in (ff, cv):
        for k, v in src.items():
            if v:
                data.setdefault(k, v)
    if not data:
        meta.problems.append("no decoder could read this file (ffmpeg/opencv unavailable or codec unsupported)")
        return meta.__dict__

    meta.duration = float(data.get("duration") or 0.0)
    meta.width = int(data.get("width") or 0)
    meta.height = int(data.get("height") or 0)
    meta.fps = float(data.get("fps") or 0.0)
    meta.frames = int(data.get("frames") or (meta.duration * meta.fps if meta.fps else 0))
    meta.has_audio = bool(data.get("has_audio", False))
    meta.codec = str(data.get("codec") or "")
    meta.ok = bool(meta.width and meta.height and meta.duration)
    if not meta.ok:
        meta.problems.append("incomplete metadata (container may be corrupt)")
    return meta.__dict__


def probe_json(path: str) -> str:
    return json.dumps(probe(path), ensure_ascii=False, indent=2)
