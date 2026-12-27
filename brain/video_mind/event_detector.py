"""Stage 7: turn scene/audio/frame signals into timestamped events."""

from __future__ import annotations

from typing import Any, Dict, List

from brain.video_mind.architecture import Event


def detect(scenes: List[Dict[str, Any]], audio: Dict[str, Any],
           frames: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Emit deterministic events with confidences derived from the raw signals."""
    events: List[Event] = []

    for scene in scenes or []:
        score = float(scene.get("score") or 0.0)
        if score >= 0.35:
            events.append(Event("scene_change", float(scene.get("start") or 0.0),
                                f"histogram delta {score:.2f}", min(0.99, score)))

    for span in (audio or {}).get("silences", []) or []:
        secs = float(span.get("seconds") or 0.0)
        if secs >= 1.0:
            events.append(Event("silence", float(span.get("start") or 0.0),
                                f"{secs:.1f}s silence", min(0.95, 0.5 + secs / 20)))

    dark = [f for f in (frames or []) if f.get("ok") and f.get("brightness", 99) < 25]
    for f in dark:
        events.append(Event("dark_frame", float(f.get("at") or 0.0),
                            f"brightness {f.get('brightness')}", 0.6))

    blurry = [f for f in (frames or []) if f.get("ok") and f.get("contrast", 99) < 6]
    if blurry:
        events.append(Event("low_detail_frames", float(blurry[0].get("at") or 0.0),
                            f"{len(blurry)} low-contrast frames", 0.5))

    events.sort(key=lambda e: e.at)
    return [e.__dict__ for e in events]
