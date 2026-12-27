"""Stage 2: choose and extract representative frames."""

from __future__ import annotations

import os
from typing import Any, Dict, List


def plan(duration: float, want: int = 8, min_gap: float = 1.0) -> List[float]:
    """Return timestamps spread evenly across the video."""
    try:
        duration = max(0.0, float(duration))
        want = max(1, min(60, int(want)))
        min_gap = max(0.1, float(min_gap))
    except (TypeError, ValueError):
        return []
    if duration <= 0:
        return [0.0]
    if duration < min_gap:
        return [duration / 2]
    span = duration - min_gap
    count = max(1, min(want, int(duration // min_gap) or 1))
    step = span / max(1, count - 1) if count > 1 else 0
    return [round(min_gap / 2 + i * step, 3) for i in range(count)]


def extract(path: str, out_dir: str, timestamps: List[float]) -> Dict[str, Any]:
    """Write frames at the given timestamps (OpenCV, no external process)."""
    frames: List[Dict[str, Any]] = []
    try:
        import cv2
    except Exception:
        return {"ok": False, "frames": frames, "error": "opencv not installed"}

    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        return {"ok": False, "frames": frames, "error": "cannot open video"}

    os.makedirs(out_dir, exist_ok=True)
    try:
        for i, ts in enumerate(timestamps):
            cap.set(cv2.CAP_PROP_POS_MSEC, float(ts) * 1000.0)
            ok, frame = cap.read()
            if not ok or frame is None:
                frames.append({"index": i, "at": ts, "ok": False})
                continue
            out = os.path.join(out_dir, f"frame_{i:03d}.jpg")
            cv2.imwrite(out, frame)
            frames.append({
                "index": i, "at": ts, "ok": True, "path": out,
                "width": int(frame.shape[1]), "height": int(frame.shape[0]),
            })
    finally:
        cap.release()
    return {"ok": any(f.get("ok") for f in frames), "frames": frames}
