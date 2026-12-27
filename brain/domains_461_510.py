"""Domain + op vocabulary for batch #161-#852 — wave 7 (#461-#510).

Wave 7 is the *perception and voice* layer of Hassan's third list:

    vision-toolkit   timm, torchvision, Supervision, Roboflow Inference,
                     RF-DETR, Grounding DINO, Grounded-SAM, DINOv2, DINOv3,
                     FastSAM, MobileSAM, MiDaS, DeepLabCut, InsightFace,
                     DeepFace, face_recognition, CompreFace, EasyOCR, docTR,
                     FiftyOne, Lightly, YOLOX, YOLOv7, YOLO-World, OneFormer,
                     Mask2Former, LightGlue, CoTracker, BoT-SORT, DeepSORT,
                     SAHI, NCNN, MNN, Dlib, scikit-image
    voice-stack      Rhasspy 3, Wyoming, openWakeWord, Porcupine, OVOS Core,
                     Leon, Mycroft Core, Kokoro, eSpeak NG, Montreal Forced
                     Aligner, Common Voice, DeepSpeech
    talking-head     Wav2Lip, SadTalker, LivePortrait

Merged with `setdefault`; `vision`, `vision-models` and `speech` already exist and
are reused — only genuinely missing ops are added.
"""
from __future__ import annotations

from typing import Dict, List

DOMAIN_OPS: Dict[str, List[str]] = {
    "vision-toolkit": ["model_zoo_plan", "tracking_plan", "embedding_plan",
                       "face_pipeline_plan", "tiling_plan"],
    "voice-stack": ["voice_asr_plan", "voice_tts_plan", "wakeword_plan", "voice_assistant_plan",
                    "alignment_plan_speech"],
    "talking-head": ["talking_head_plan", "lip_sync_plan", "portrait_plan"],
}

OP_IMPL: Dict[str, str] = {
    # vision-toolkit
    "model_zoo_plan": "batch461_impl:model_zoo_plan",
    "tracking_plan": "batch461_impl:tracking_plan",
    "embedding_plan": "batch461_impl:embedding_plan",
    "face_pipeline_plan": "batch461_impl:face_pipeline_plan",
    "tiling_plan": "batch461_impl:tiling_plan",
    # voice-stack
    "voice_asr_plan": "batch461_impl:asr_plan",
    "voice_tts_plan": "batch461_impl:tts_plan",
    "wakeword_plan": "batch461_impl:wakeword_plan",
    "voice_assistant_plan": "batch461_impl:voice_assistant_plan",
    "alignment_plan_speech": "batch461_impl:alignment_plan_speech",
    # talking-head
    "talking_head_plan": "batch461_impl:talking_head_plan",
    "lip_sync_plan": "batch461_impl:lip_sync_plan",
    "portrait_plan": "batch461_impl:portrait_plan",
}

OP_PARAMS: Dict[str, List[str]] = {
    "model_zoo_plan": ["task", "dataset_size", "classes", "budget_ms", "device"],
    "tracking_plan": ["objects", "fps", "video_seconds", "reid"],
    "embedding_plan": ["images", "dim", "metric"],
    "face_pipeline_plan": ["faces", "purpose", "privacy"],
    "tiling_plan": ["image_width", "image_height", "tile_size", "overlap"],
    "voice_asr_plan": ["audio_hours", "language", "realtime_factor", "engine"],
    "voice_tts_plan": ["characters", "languages", "engine", "voice"],
    "wakeword_plan": ["phrases", "false_accept_budget", "device"],
    "voice_assistant_plan": ["skills", "asr", "tts", "wake"],
    "alignment_plan_speech": ["audio_seconds", "words", "language"],
    "talking_head_plan": ["video_seconds", "resolution", "device"],
    "lip_sync_plan": ["video_seconds", "audio_seconds", "resolution"],
    "portrait_plan": ["portraits", "output_seconds", "device"],
}

__all__ = ["DOMAIN_OPS", "OP_IMPL", "OP_PARAMS"]
