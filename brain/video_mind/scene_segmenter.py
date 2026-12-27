"""Stage 3: detect scene changes with a histogram difference (no ML model)."""

from __future__ import annotations

from typing import Any, Dict, List

from brain.video_mind.architecture import Scene


def detect(path: str, threshold: float = 0.35, step: int = 10, max_checks: int = 6000) -> List[Dict[str, Any]]:
    """Sample every `step` frames and cut when the colour histogram jumps.

    Returns scenes as [{index,start,end,score}]. Falls back to a single scene
    covering the whole clip when OpenCV is unavailable.
    """
    try:
        import cv2
        import numpy as np
    except Exception:
        return [Scene(0, 0.0, 0.0, 0.0).__dict__]

    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        return [Scene(0, 0.0, 0.0, 0.0).__dict__]

    try:
        fps = float(cap.get(cv2.CAP_PROP_FPS) or 25.0)
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        duration = total / fps if fps else 0.0
        step = max(1, int(step))
        cuts: List[Dict[str, Any]] = []
        prev = None
        idx = 0
        checks = 0
        while checks < max_checks:
            ok, frame = cap.read()
            if not ok:
                break
            if idx % step == 0:
                checks += 1
                small = cv2.resize(frame, (64, 36))
                hist = cv2.calcHist([small], [0, 1, 2], None, [8, 8, 8], [0, 256, 0, 256, 0, 256])
                cv2.normalize(hist, hist)
                if prev is not None:
                    score = float(1.0 - cv2.compareHist(prev, hist, cv2.HISTCMP_CORREL))
                    if score >= threshold:
                        cuts.append({"at": round(idx / fps, 3), "score": round(score, 4)})
                prev = hist
            idx += 1
        if total and idx < total:
            duration = idx / fps if fps else duration
    finally:
        cap.release()

    scenes: List[Scene] = []
    start = 0.0
    for i, cut in enumerate(cuts):
        scenes.append(Scene(i, start, cut["at"], cut["score"]))
        start = cut["at"]
    scenes.append(Scene(len(scenes), start, round(duration, 3), 0.0))
    return [s.__dict__ for s in scenes]
