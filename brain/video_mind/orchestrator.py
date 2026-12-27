"""Full VideoMind run: probe → frames → scenes → vision → OCR → audio → summary."""

from __future__ import annotations

import json
import os
import shutil
import tempfile
from typing import Any, Dict, List, Optional

from brain.video_mind import (audio_analyst, event_detector, fact_verifier,
                              frame_sampler, ingestion_engine, ocr_reader,
                              safety_guard, scene_segmenter, summarizer,
                              vision_analyst)
from brain.video_mind.architecture import Report, capability_report


def analyze_video(path: str, want_frames: int = 6, run_ocr: bool = True,
                  claims: Optional[List[str]] = None, max_seconds: float = 0.0,
                  keep_frames: bool = False) -> Dict[str, Any]:
    """Analyze one local video file and return a Report dict.

    Every stage degrades independently: a missing codec or library lowers
    coverage instead of aborting the run, and `notes` always states what was
    skipped and why.
    """
    notes: List[str] = []
    check = safety_guard.check_video(path)
    if not check.get("ok"):
        return {"ok": False, "error": "safety check failed", "problems": check.get("problems", [])}

    meta = ingestion_engine.probe(path)
    if not meta.get("ok"):
        notes.append("metadata incomplete; downstream stages are best-effort")
    if max_seconds and meta.get("duration", 0) > max_seconds:
        notes.append(f"video longer than {max_seconds}s; analysis uses first {max_seconds}s")
        meta["duration"] = max_seconds

    frames_dir = tempfile.mkdtemp(prefix="oktimas_vm_")
    frames: List[Dict[str, Any]] = []
    scenes: List[Dict[str, Any]] = [{"index": 0, "start": 0.0,
                                     "end": float(meta.get("duration") or 0.0), "score": 0.0}]
    vision_rows: List[Dict[str, Any]] = []
    ocr: Dict[str, Any] = {"ok": False, "lines": [], "text": ""}
    audio: Dict[str, Any] = {"ok": False, "silences": []}
    events: List[Dict[str, Any]] = []
    try:
        stamps = frame_sampler.plan(meta.get("duration", 0.0), want=want_frames)
        extracted = frame_sampler.extract(path, frames_dir, stamps)
        if not extracted.get("ok"):
            notes.append(f"frame extraction failed: {extracted.get('error', 'unknown')}")
        frames = extracted.get("frames", [])
        frame_paths = [f["path"] for f in frames if f.get("ok")]

        scenes = scene_segmenter.detect(path)
        if len(scenes) <= 1:
            notes.append("no scene cuts detected (single continuous shot or short clip)")

        vision_rows = vision_analyst.analyze(frame_paths)
        for row, frame in zip(vision_rows, [f for f in frames if f.get("ok")]):
            frame.update({k: row[k] for k in ("brightness", "contrast", "dominant_rgb")
                          if k in row})

        if run_ocr:
            ocr = ocr_reader.read(frame_paths)
            if not ocr.get("available"):
                notes.append("OCR unavailable (pytesseract not installed)")
        else:
            notes.append("OCR disabled by request")

        audio = audio_analyst.analyze(path)
        if audio.get("note"):
            notes.append(audio["note"])

        events = event_detector.detect(scenes, audio, frames)
    finally:
        if not keep_frames:
            shutil.rmtree(frames_dir, ignore_errors=True)
        else:
            notes.append(f"frames kept at {frames_dir}")

    text_for_summary = ocr.get("text", "")
    summary = (summarizer.summarize(text_for_summary) if text_for_summary.strip()
               else {"ok": False, "summary": "", "note": "no OCR text to summarize"})
    if text_for_summary.strip():
        notes.append("summary is extractive from OCR text, not from audio speech")

    claims_out = fact_verifier.verify(claims, text_for_summary) if claims else []
    caps = capability_report()
    if not caps.get("pytesseract"):
        notes.append("install tesseract + pytesseract to enable on-screen text")
    if not caps.get("opencv"):
        notes.append("install opencv-python for frames, scenes and visual stats")

    report = Report(
        meta=meta,
        scenes=scenes,
        events=events,
        frames=frames,
        ocr_text=ocr.get("text", ""),
        summary=summary.get("summary", ""),
        claims=claims_out,
        notes=notes,
    ).as_dict()
    report.update({
        "ok": True,
        "vision": vision_analyst.summarize_stats(vision_rows),
        "audio": {k: v for k, v in audio.items() if k != "silences"},
        "capabilities": caps,
    })
    return report


def analyze_video_json(path: str, **kwargs) -> str:
    return json.dumps(analyze_video(path, **kwargs), ensure_ascii=False, indent=2)
