# -*- coding: utf-8 -*-
r"""Scene Detect Layer — native stdlib port of Breakthrough/PySceneDetect.

Upstream: https://github.com/Breakthrough/PySceneDetect (BSD-3-Clause,
LICENSE verbatim in ``external/scene_detect/LICENSE``).  Reconstruction
2026-11-30, repo #24 of Hassan's 87-repo list (WAVE15 Group B).

Ported patterns (no OpenCV, no video decode, no network):
  * Content detector — mean absolute difference of downsampled frame
    histograms / brightness / edge density with threshold.
  * Adaptive detector — rolling-window baseline + adaptive multiplier.
  * Histogram detector — pairwise histogram distance with min-scene-length.
  * Scene list builder (start/end/duration/score) + JSONL export.
  * Append-only redacted audit; never raises.

Frames are caller-supplied feature dicts (no image bytes are read or logged):
``{"hist": [ floats ], "bright": float, "edges": float}``.
"""
from __future__ import annotations

import hashlib
import json
import os
import tempfile
import time
from typing import Any, Iterable

_VERSION = "1.0.0"
_UPSTREAM = "Breakthrough/PySceneDetect"
_LICENSE = "BSD-3-Clause"

_BASE = os.environ.get(
    "OKTIMAS_SCENE_DIR",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"),
)
_EXPORT = os.path.join(_BASE, "scene_detect_export.jsonl")
_AUDIT = os.path.join(_BASE, "scene_detect_audit.jsonl")

_DETECTORS = ("content", "adaptive", "histogram")
import re  # noqa: E402

_SECRET_RE = re.compile(
    r"(sk-[A-Za-z0-9_\-]{8,}|ghp_[A-Za-z0-9]{8,}|AKIA[A-Za-z0-9]{8,}"
    r"|Bearer\s+[A-Za-z0-9._\-]{8,}"
    r"|(?:api[_-]?key|token|secret)=[A-Za-z0-9._\-]{8,})",
    re.IGNORECASE,
)
_URL_RE = re.compile(
    r"^(https?|ftp|file|ws|wss)://", re.IGNORECASE)


def _redact(value: Any) -> str:
    return _SECRET_RE.sub(lambda m: m.group(0)[:4] + "***MASKED***", str(value))[:300]


def _text(value: Any, limit: int = 512) -> str:
    s = str(value or "")
    if len(s) > limit:
        raise ValueError(f"input too long (max {limit})")
    if _URL_RE.match(s.strip()):
        raise ValueError("URL input rejected")
    return s


def _stamp() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def _append(path: str, row: dict[str, Any]) -> None:
    try:
        os.makedirs(_BASE, exist_ok=True)
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    except OSError:
        pass


def _audit(act: str, detail: Any = "") -> None:
    body = {"ts": _stamp(), "act": _redact(act)[:80], "d": _redact(detail)}
    _append(_AUDIT, dict(body, hash=hashlib.sha256(
        json.dumps(body, sort_keys=True).encode("utf-8")).hexdigest()))


def _ok(op: str, **kw: Any) -> dict[str, Any]:
    out = {"ok": True, "op": op}
    out.update(kw)
    return out


def _err(op: str, reason: str) -> dict[str, Any]:
    return {"ok": False, "op": op, "error": _redact(reason)}


def normalize_frames(frames: Iterable[dict[str, Any]],
                     max_frames: int = 10000) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for idx, frame in enumerate(frames):
        if idx >= max_frames:
            raise ValueError(f"max {max_frames} frames")
        if not isinstance(frame, dict):
            raise ValueError("frame must be a dict")
        hist = frame.get("hist", [])
        if not isinstance(hist, (list, tuple)) or len(hist) > 256:
            raise ValueError("hist must be <=256 floats")
        clean_hist = [round(float(x), 6) for x in hist[:256]]
        rows.append({
            "index": idx,
            "hist": clean_hist,
            "bright": round(float(frame.get("bright", 0.0)), 6),
            "edges": round(float(frame.get("edges", 0.0)), 6),
        })
    if not rows:
        raise ValueError("no frames")
    return rows


def frame_score(a: dict[str, Any], b: dict[str, Any]) -> float:
    ha, hb = a["hist"], b["hist"]
    if ha and hb and len(ha) == len(hb):
        hist_delta = sum(abs(x - y) for x, y in zip(ha, hb)) / len(ha)
    else:
        hist_delta = 0.0
    bright_delta = abs(a["bright"] - b["bright"]) / 255.0
    edge_delta = abs(a["edges"] - b["edges"])
    return round(0.6 * hist_delta + 0.25 * bright_delta + 0.15 * edge_delta, 6)


def detect(frames: list[dict[str, Any]], detector: str = "content",
           threshold: float = 0.3, min_scene_len: int = 15,
           fps: float = 30.0, adaptive_multiplier: float = 2.0,
           window: int = 10) -> dict[str, Any]:
    detector = _text(detector, 32).lower()
    if detector not in _DETECTORS:
        raise ValueError("detector must be content|adaptive|histogram")
    threshold = float(threshold)
    if not (0.01 <= threshold <= 10.0):
        raise ValueError("threshold must be 0.01-10")
    min_scene_len = int(min_scene_len)
    if not (1 <= min_scene_len <= 100000):
        raise ValueError("min_scene_len out of range")
    fps = float(fps)
    if not (0.1 <= fps <= 240.0):
        raise ValueError("fps must be 0.1-240")
    window = int(window)
    if not (2 <= window <= 200):
        raise ValueError("window must be 2-200")
    adaptive_multiplier = float(adaptive_multiplier)
    if not (1.0 <= adaptive_multiplier <= 10.0):
        raise ValueError("adaptive_multiplier must be 1-10")
    rows = normalize_frames(frames)
    cuts: list[dict[str, Any]] = []
    last_cut = -min_scene_len
    scores: list[float] = []
    for i in range(1, len(rows)):
        score = frame_score(rows[i - 1], rows[i])
        scores.append(score)
        if detector == "content":
            fired = score >= threshold
        elif detector == "histogram":
            fired = score >= threshold and (i - last_cut) >= min_scene_len
        else:
            lo = max(0, i - window)
            baseline = sum(scores[lo:i]) / max(1, len(scores[lo:i]))
            fired = score >= max(threshold, baseline * adaptive_multiplier)
            fired = fired and (i - last_cut) >= min_scene_len
        if fired:
            cuts.append({
                "frame": i, "time": round(i / fps, 3),
                "score": score, "detector": detector,
            })
            last_cut = i
    return {"cuts": cuts, "scores": scores, "frames": len(rows),
            "fps": fps, "detector": detector}


def scenes(frames: list[dict[str, Any]], **kw: Any) -> dict[str, Any]:
    result = detect(frames, **kw)
    cuts = result["cuts"]
    rows: list[dict[str, Any]] = []
    starts = [0] + [c["frame"] for c in cuts]
    ends = [c["frame"] for c in cuts] + [result["frames"]]
    fps = result["fps"]
    for i, (start, end) in enumerate(zip(starts, ends)):
        rows.append({
            "scene": i + 1, "start_frame": start, "end_frame": end,
            "start_time": round(start / fps, 3),
            "end_time": round(end / fps, 3),
            "duration": round((end - start) / fps, 3),
        })
    return {"scenes": rows, "cut_count": len(cuts),
            "cuts": cuts, "detector": result["detector"]}


def tool_scene_detect(op: str = "check", detector: str = "content",
                      threshold: float = 0.3, min_scene_len: int = 15,
                      fps: float = 30.0,
                      adaptive_multiplier: float = 2.0,
                      window: int = 10, frames: list | None = None,
                      name: str = "", limit: int = 20) -> dict[str, Any]:
    """Scene Detect dispatcher — never raises; frames are feature dicts."""
    op = str(op or "check").strip().lower().replace("-", "_")
    try:
        if op in ("check", "version"):
            return _ok(op, version=_VERSION, upstream=_UPSTREAM,
                       license=_LICENSE, detectors=list(_DETECTORS))
        if op == "detect":
            result = detect(frames or [], detector, threshold,
                            min_scene_len, fps, adaptive_multiplier, window)
            _audit("detect", f"{detector} frames={result['frames']} cuts={len(result['cuts'])}")
            return _ok("detect", **result)
        if op == "scenes":
            result = scenes(frames or [], detector=detector,
                            threshold=threshold, min_scene_len=min_scene_len,
                            fps=fps, adaptive_multiplier=adaptive_multiplier,
                            window=window)
            _audit("scenes", f"{detector} scenes={result['cut_count'] + 1}")
            return _ok("scenes", **result)
        if op == "export":
            result = scenes(frames or [], detector=detector,
                            threshold=threshold, min_scene_len=min_scene_len,
                            fps=fps, adaptive_multiplier=adaptive_multiplier,
                            window=window)
            token = hashlib.sha256(
                json.dumps(result, sort_keys=True).encode("utf-8")
            ).hexdigest()[:16]
            _append(_EXPORT, {"ts": _stamp(), "name": _text(name, 64),
                              "token": token, "data": result})
            _audit("export", token)
            return _ok("export", token=token, **result)
        if op in ("events", "audit"):
            limit = max(1, min(int(limit), 200))
            rows: list[dict[str, Any]] = []
            try:
                with open(_AUDIT, "r", encoding="utf-8") as fh:
                    for line in fh:
                        if line.strip():
                            try:
                                rows.append(json.loads(line))
                            except ValueError:
                                continue
            except OSError:
                pass
            return _ok("events", events=rows[-limit:],
                       count=min(len(rows), limit))
        if op == "stats":
            return _ok("stats", version=_VERSION, upstream=_UPSTREAM,
                       license=_LICENSE, detectors=list(_DETECTORS),
                       export_file=_EXPORT)
        return _err(op, f"unknown op: {op}")
    except Exception as exc:
        return _err(op, f"{type(exc).__name__}: {exc}")


def handle_scene_detect_command(text: str, user_input: str = "") -> str:
    """Simple route. Frames are passed by name via scene_detect_frames(name)."""
    parts = str(text or "").split()
    op = parts[1] if len(parts) > 1 else "check"
    kv: dict[str, str] = {}
    for item in parts[2:]:
        if "=" in item:
            k, v = item.split("=", 1)
            kv[k.strip().lower()] = v.strip()
    kwargs: dict[str, Any] = {}
    for key, value in kv.items():
        if key in ("min_scene_len", "window", "limit"):
            try:
                kwargs[key] = int(value)
            except ValueError:
                return _redact(f"invalid integer for {key}")
        elif key in ("threshold", "fps", "adaptive_multiplier"):
            try:
                kwargs[key] = float(value)
            except ValueError:
                return _redact(f"invalid float for {key}")
        else:
            kwargs[key] = value
    return json.dumps(tool_scene_detect(op=op, **kwargs), ensure_ascii=False)


# Optional named frame buffers (in-process only, never persisted).
_FRAMES: dict[str, list[dict[str, Any]]] = {}


def frames_register(name: str, frames: Iterable[dict[str, Any]]) -> dict[str, Any]:
    name = _text(name, 64)
    if not name.replace("_", "").isalnum():
        raise ValueError("invalid frame buffer name")
    _FRAMES[name] = normalize_frames(frames)
    return _ok("frames_register", name=name, count=len(_FRAMES[name]))


def frames_get(name: str) -> list[dict[str, Any]]:
    name = _text(name, 64)
    if name not in _FRAMES:
        raise KeyError(f"frame buffer not found: {name}")
    return _FRAMES[name]


__all__ = [
    "tool_scene_detect", "handle_scene_detect_command", "frames_register",
    "frames_get", "normalize_frames", "frame_score", "detect", "scenes",
    "VERSION",
]

VERSION = _VERSION
