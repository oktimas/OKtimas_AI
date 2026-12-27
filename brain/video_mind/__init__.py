"""VideoMind — deterministic video understanding pipeline for OKTIMAS.

Every stage is offline and dependency-optional: OpenCV/ffmpeg/PIL are used when
present, and the pipeline degrades to metadata-only instead of failing. No LLM is
called here; language steps are extractive and report their own confidence.
"""

from brain.video_mind.ingestion_engine import probe, probe_json
from brain.video_mind.frame_sampler import plan as sample_plan, extract as extract_frames
from brain.video_mind.scene_segmenter import detect as detect_scenes
from brain.video_mind.vision_analyst import analyze as analyze_frames
from brain.video_mind.ocr_reader import read as read_frames
from brain.video_mind.audio_analyst import analyze as analyze_audio
from brain.video_mind.event_detector import detect as detect_events
from brain.video_mind.fact_verifier import verify as verify_claims
from brain.video_mind.summarizer import summarize
from brain.video_mind.qa_editor import trim_plan
from brain.video_mind.safety_guard import check_video, scan_text
from brain.video_mind.orchestrator import analyze_video, analyze_video_json

__all__ = [
    "probe", "probe_json", "sample_plan", "extract_frames", "detect_scenes",
    "analyze_frames", "read_frames", "analyze_audio", "detect_events",
    "verify_claims", "summarize", "trim_plan", "check_video", "scan_text",
    "analyze_video", "analyze_video_json",
]
