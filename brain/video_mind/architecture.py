"""Pipeline contract and shared types for VideoMind."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

PIPELINE_STAGES = [
    "safety_guard.check_video",
    "ingestion_engine.probe",
    "frame_sampler.extract",
    "scene_segmenter.detect",
    "vision_analyst.analyze",
    "ocr_reader.read",
    "audio_analyst.analyze",
    "event_detector.detect",
    "summarizer.summarize",
    "fact_verifier.verify",
]


@dataclass
class VideoMeta:
    path: str
    ok: bool
    duration: float = 0.0
    width: int = 0
    height: int = 0
    fps: float = 0.0
    frames: int = 0
    has_audio: bool = False
    codec: str = ""
    bytes: int = 0
    problems: List[str] = field(default_factory=list)


@dataclass
class Scene:
    index: int
    start: float
    end: float
    score: float = 0.0


@dataclass
class Event:
    kind: str
    at: float
    detail: str = ""
    confidence: float = 0.0


@dataclass
class Report:
    meta: Dict[str, Any]
    scenes: List[Dict[str, Any]]
    events: List[Dict[str, Any]]
    frames: List[Dict[str, Any]]
    ocr_text: str
    summary: str
    claims: List[Dict[str, Any]]
    notes: List[str] = field(default_factory=list)

    def as_dict(self) -> Dict[str, Any]:
        return {
            "meta": self.meta,
            "scenes": self.scenes,
            "events": self.events,
            "frames": self.frames,
            "ocr_text": self.ocr_text,
            "summary": self.summary,
            "claims": self.claims,
            "notes": self.notes,
        }


def optional(name: str) -> bool:
    try:
        __import__(name)
        return True
    except Exception:
        return False


def capability_report() -> Dict[str, bool]:
    return {
        "opencv": optional("cv2"),
        "pillow": optional("PIL"),
        "numpy": optional("numpy"),
        "pytesseract": optional("pytesseract"),
    }
