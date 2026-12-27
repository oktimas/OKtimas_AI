"""Wave-7 implementations for batch #161-#852 (#461-#510).

Behind these repos:

  vision-toolkit   timm, torchvision, Supervision, Roboflow Inference, RF-DETR,
                   Grounding DINO, Grounded-SAM, DINOv2/v3, FastSAM, MobileSAM,
                   MiDaS, DeepLabCut, InsightFace, DeepFace, face_recognition,
                   CompreFace, EasyOCR, docTR, FiftyOne, Lightly, YOLOX,
                   YOLOv7, YOLO-World, OneFormer, Mask2Former, LightGlue,
                   CoTracker, BoT-SORT, DeepSORT, SAHI, NCNN, MNN, Dlib,
                   scikit-image
  voice-stack      Rhasspy 3, Wyoming, openWakeWord, Porcupine, OVOS Core,
                   Leon, Mycroft Core, Kokoro, eSpeak NG, Montreal Forced
                   Aligner, Common Voice, DeepSpeech
  talking-head     Wav2Lip, SadTalker, LivePortrait

House code, stdlib only, offline.  Nothing decodes a video, loads a model, speaks
or clones a voice: every op computes a plan, a budget or an audit from data the
caller supplies.  Face and voice ops carry the privacy rules inline, because a
face pipeline without consent is the failure mode that matters.
"""
from __future__ import annotations

import math
import re
from typing import Any, Dict, List

from brain import repo_bridge as rb


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def _as_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    if isinstance(value, str):
        text = value.strip()
        if text.startswith("["):
            try:
                import json
                parsed = json.loads(text)
                if isinstance(parsed, list):
                    return parsed
            except Exception:
                pass
        return [text] if text else []
    return [value]


def _num(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except Exception:
        return default


def _int(value: Any, default: int = 0) -> int:
    try:
        return int(value)
    except Exception:
        return default


def _missing(what: str, example: Any) -> Dict[str, Any]:
    return {"ok": False, "error": what + " required", "example": example}


def _round(value: float, digits: int = 2) -> float:
    return round(float(value), digits)


# =========================================================================== #
# vision-toolkit
# =========================================================================== #
_MODEL_CHOICES = {
    "detection": {"small": "yolox", "balanced": "rf-detr", "open_vocab": "grounding-dino"},
    "segmentation": {"small": "fastsam", "balanced": "mask2former",
                     "open_vocab": "grounded-sam"},
    "classification": {"small": "mobilenetv3", "balanced": "convnext",
                       "embedding": "dinov2"},
    "depth": {"small": "midas-small", "balanced": "midas"},
    "pose": {"balanced": "hrnet", "animal": "deeplabcut"},
    "ocr": {"balanced": "doctr", "multilingual": "easyocr"},
}


def model_zoo_plan(task: str = "", dataset_size: int = 0, classes: int = 0,
                   budget_ms: float = 0.0, device: str = "") -> Dict[str, Any]:
    """Pick a timm/torchvision/YOLO-style model for the task and the latency budget."""
    job = rb.clean(task or "", 40).lower()
    if not job:
        return _missing("task", {"task": "detection", "dataset_size": 5000,
                                 "classes": 10, "budget_ms": 30, "device": "gpu"})
    n = max(0, _int(dataset_size, 0))
    c = max(0, _int(classes, 0))
    budget = _num(budget_ms, 0.0)
    dev = rb.clean(device or "gpu", 20).lower()
    family = _MODEL_CHOICES.get(job)
    if family is None:
        return {"ok": False, "error": "unknown task %r" % job,
                "known": sorted(_MODEL_CHOICES)}
    if n and n < 1000:
        size_tier = "small"
    elif job in ("detection", "segmentation") and c > 500:
        size_tier = "open_vocab"
    elif budget and budget > 100:
        size_tier = "balanced"
    else:
        size_tier = "balanced"
    pick = family.get(size_tier) or next(iter(family.values()))
    warnings = []
    if dev == "cpu" and budget and budget < 50:
        warnings.append("a 50ms budget on CPU is unrealistic for deep models")
    if n and n < 500:
        warnings.append("under 500 samples: start from a pretrained checkpoint")
    if job == "detection" and not c:
        warnings.append("class count not given; anchors and heads depend on it")
    return {"ok": True, "task": job, "dataset_size": n, "classes": c,
            "device": dev, "recommended": pick, "tier": size_tier,
            "alternatives": sorted(set(family.values())),
            "steps": ["freeze the label schema first",
                      "start from pretrained weights",
                      "evaluate on a fixed held-out split",
                      "export only after the accuracy bar is met"],
            "warnings": warnings,
            "verdict": "model plan ready" if not warnings else "%d warning(s)" % len(warnings)}


def tracking_plan(objects: int = 0, fps: float = 0.0, video_seconds: float = 0.0,
                  reid: bool = False) -> Dict[str, Any]:
    """Plan multi-object tracking (BoT-SORT/DeepSORT/CoTracker) and its ID budget."""
    n = max(0, _int(objects, 0))
    rate = max(0.0, _num(fps, 0.0))
    span = max(0.0, _num(video_seconds, 0.0))
    if n <= 0 or rate <= 0 or span <= 0:
        return _missing("objects, fps, video_seconds",
                        {"objects": 20, "fps": 30, "video_seconds": 60,
                         "reid": True})
    frames = int(rate * span)
    detections = frames * n
    # per-frame association is roughly O(n^2) in objects
    ops = frames * (n ** 2)
    return {
        "ok": True, "objects": n, "fps": rate, "frames": frames,
        "detections": detections, "association_ops": ops,
        "reid": bool(reid),
        "recommended": "bot-sort" if reid else "sort-style",
        "advice": ["tune min_hits/max_age on a real clip, not defaults",
                   "re-ID costs another embedding pass per detection" if reid
                   else "without re-ID, IDs break on occlusion"],
        "verdict": "tracking plan ready"}


def embedding_plan(images: int = 0, dim: int = 0, metric: str = "cosine") -> Dict[str, Any]:
    """Plan an image-embedding pass (DINOv2/v3/LightGlue-style) and its cost."""
    n = max(0, _int(images, 0))
    d = max(0, _int(dim, 0))
    if n <= 0:
        return _missing("images and dim",
                        {"images": 100000, "dim": 768, "metric": "cosine"})
    if d <= 0:
        d = 768
    emb_bytes = n * d * 4
    gb = emb_bytes / (1024 ** 3)
    met = rb.clean(metric or "cosine", 20).lower()
    if met not in ("cosine", "l2", "ip", "dot"):
        met = "cosine"
    return {
        "ok": True, "images": n, "dim": d, "metric": met,
        "vectors_gb": _round(gb, 2),
        "recommended_index": "hnsw" if n <= 1000000 else "ivf_pq",
        "steps": ["normalise vectors before indexing if metric is cosine",
                  "store the model name + version with the vectors",
                  "re-embed everything when the model changes"],
        "verdict": "embedding plan ready"}


def face_pipeline_plan(faces: int = 0, purpose: str = "",
                       privacy: Any = None) -> Dict[str, Any]:
    """Plan a face pipeline AND state the privacy rules it must satisfy."""
    n = max(0, _int(faces, 0))
    goal = rb.clean(purpose or "", 80).lower()
    if n <= 0 or not goal:
        return _missing("faces and purpose",
                        {"faces": 1000, "purpose": "detect, not identify",
                         "privacy": {"consent": True, "retention_days": 0}})
    rules = _as_dict_privacy(privacy)
    identifying = bool(re.search(r"(identify|recogni|match|identity)", goal))
    problems = []
    if identifying and not rules.get("consent"):
        problems.append("face identification requires documented consent")
    if identifying and not rules.get("retention_days"):
        problems.append("identification needs an explicit retention policy")
    return {
        "ok": True, "faces": n, "purpose": goal,
        "identifying": identifying,
        "privacy": rules,
        "problems": problems,
        "pipeline": ["detect faces (no identity)",
                     "align and crop",
                     "embed only if identification is actually needed",
                     "store embeddings, not raw images, where possible"],
        "hard_rules": ["on-device processing by default",
                       "never upload face crops without explicit approval",
                       "a deletion must remove the vectors too"],
        "verdict": "blocked by privacy rules" if problems else "face plan ready"}


def _as_dict_privacy(value: Any) -> Dict[str, Any]:
    if isinstance(value, dict):
        return value
    return {"consent": False, "retention_days": 0, "on_device": True}


def tiling_plan(image_width: int = 0, image_height: int = 0,
                tile_size: int = 0, overlap: float = 0.2) -> Dict[str, Any]:
    """Plan SAHI-style tiled inference for large images (overlap arithmetic)."""
    w = max(0, _int(image_width, 0))
    h = max(0, _int(image_height, 0))
    size = max(0, _int(tile_size, 0))
    if w <= 0 or h <= 0 or size <= 0:
        return _missing("image_width, image_height, tile_size",
                        {"image_width": 8000, "image_height": 6000,
                         "tile_size": 640, "overlap": 0.2})
    ov = min(0.9, max(0.0, _num(overlap, 0.2)))
    stride = max(1, int(size * (1 - ov)))
    cols = max(1, math.ceil((w - size) / stride) + 1)
    rows = max(1, math.ceil((h - size) / stride) + 1)
    tiles = rows * cols
    covered = tiles * size * size
    return {
        "ok": True, "image": [w, h], "tile_size": size, "overlap": ov,
        "stride": stride, "tiles": tiles, "layout": [rows, cols],
        "redundancy": _round(covered / float(w * h), 2),
        "advice": ["merge detections with NMS across tile borders",
                   "overlap must exceed the largest object's size",
                   "small objects need smaller tiles, not more overlap alone"],
        "verdict": "%d tiles at %d%% overlap" % (tiles, int(ov * 100))}


# =========================================================================== #
# voice-stack
# =========================================================================== #
_ASR_ENGINES = {
    "whisper": {"rtf": 0.1, "offline": True, "langs": "multi"},
    "deepspeech": {"rtf": 0.3, "offline": True, "langs": "en"},
    "vosk": {"rtf": 0.15, "offline": True, "langs": "many"},
    "cloud": {"rtf": 0.05, "offline": False, "langs": "multi"},
}


def asr_plan(audio_hours: float = 0.0, language: str = "",
             realtime_factor: float = 0.0, engine: str = "") -> Dict[str, Any]:
    """Plan speech recognition: engine, throughput and offline requirement."""
    hours = max(0.0, _num(audio_hours, 0.0))
    if hours <= 0:
        return _missing("audio_hours",
                        {"audio_hours": 10, "language": "ur", "engine": "whisper"})
    lang = rb.clean(language or "en", 20).lower()
    hint = rb.clean(engine or "", 20).lower()
    if not hint:
        hint = "whisper" if lang != "en" else "vosk"
    spec = _ASR_ENGINES.get(hint)
    if spec is None:
        return {"ok": False, "error": "unknown ASR engine %r" % hint,
                "known": sorted(_ASR_ENGINES)}
    rtf = _num(realtime_factor, 0.0) or spec["rtf"]
    process_hours = hours * rtf
    return {
        "ok": True, "audio_hours": hours, "language": lang, "engine": hint,
        "offline": spec["offline"], "realtime_factor": rtf,
        "process_hours": _round(process_hours, 2),
        "warnings": (["cloud ASR sends audio off-device; needs approval"]
                     if not spec["offline"] else []),
        "steps": ["normalise to 16 kHz mono first",
                  "segment long audio (30s windows work well for whisper)",
                  "keep timestamps so text can be cited back to the audio"],
        "verdict": "ASR plan ready"}


def tts_plan(characters: int = 0, languages: Any = None, engine: str = "",
             voice: str = "") -> Dict[str, Any]:
    """Plan speech synthesis (Kokoro/eSpeak NG) including the clone-consent rule."""
    n = max(0, _int(characters, 0))
    langs = [rb.clean(l, 10) for l in _as_list(languages) if rb.clean(l, 10)]
    if n <= 0:
        return _missing("characters",
                        {"characters": 50000, "languages": ["en", "ur"],
                         "engine": "kokoro"})
    hint = rb.clean(engine or "kokoro", 20).lower()
    voice_name = rb.clean(voice or "default", 60)
    cloning = bool(re.search(r"(clone|copy|imitate|mimic)", voice_name, re.I))
    words = n / 5.0
    minutes = words / 150.0
    return {
        "ok": True, "characters": n, "words": int(words),
        "estimated_minutes": _round(minutes, 1),
        "languages": langs or ["en"], "engine": hint,
        "voice": voice_name, "cloning": cloning,
        "problems": (["voice cloning needs the speaker's explicit written consent"]
                     if cloning else []),
        "steps": ["strip markup before synthesis",
                  "split at sentence boundaries, not mid-phrase",
                  "keep the phoneme/pronunciation overrides in a file"],
        "verdict": "blocked: consent required" if cloning else "TTS plan ready"}


def wakeword_plan(phrases: Any = None, false_accept_budget: float = 1.0,
                  device: str = "") -> Dict[str, Any]:
    """Plan a wake-word detector (openWakeWord/Porcupine) with a false-accept budget."""
    words = [rb.clean(p, 40) for p in _as_list(phrases) if rb.clean(p, 40)]
    if not words:
        return _missing("phrases", {"phrases": ["oktimas"], 
                                    "false_accept_budget": 1.0, "device": "cpu"})
    budget = max(0.0, _num(false_accept_budget, 1.0))
    dev = rb.clean(device or "cpu", 20).lower()
    # one false accept per N hours scales with the budget
    hours_between = 24.0 / budget if budget > 0 else float("inf")
    return {
        "ok": True, "phrases": words, "device": dev,
        "false_accept_budget_per_day": budget,
        "expected_hours_between_false_accepts": _round(hours_between, 1),
        "recommended": "openwakeword" if len(words) > 1 else "porcupine",
        "advice": ["use 2-3 syllable phrases; short words false-trigger",
                   "test on real noisy audio before shipping",
                   "require a second confirmation for destructive actions"],
        "verdict": "wake-word plan ready"}


def voice_assistant_plan(skills: Any = None, asr: str = "",
                         tts: str = "", wake: str = "") -> Dict[str, Any]:
    """Plan a local voice assistant (Rhasspy/OVOS/Leon/Mycroft) end to end."""
    skill_list = [rb.clean(s, 60) for s in _as_list(skills) if rb.clean(s, 60)]
    if not skill_list:
        return _missing("skills", {"skills": ["timer", "weather", "notes"],
                                   "asr": "whisper", "tts": "kokoro",
                                   "wake": "openwakeword"})
    return {
        "ok": True, "skills": skill_list, "count": len(skill_list),
        "pipeline": {"wake": rb.clean(wake or "openwakeword", 30),
                     "asr": rb.clean(asr or "whisper", 30),
                     "nlu": "intent -> skill",
                     "tts": rb.clean(tts or "kokoro", 30)},
        "latency_budget_ms": {"wake": 200, "asr": 1500, "nlu": 100,
                              "tts": 500, "total": 2300},
        "rules": ["all audio stays on-device by default",
                  "every destructive skill needs a spoken confirmation",
                  "a wake word alone never authorises an action"],
        "verdict": "assistant plan ready"}


def alignment_plan_speech(audio_seconds: float = 0.0, words: int = 0,
                          language: str = "") -> Dict[str, Any]:
    """Plan forced alignment (Montreal Forced Aligner) for word timestamps."""
    sec = max(0.0, _num(audio_seconds, 0.0))
    n = max(0, _int(words, 0))
    if sec <= 0 or n <= 0:
        return _missing("audio_seconds and words",
                        {"audio_seconds": 3600, "words": 9000, "language": "en"})
    rate = n / sec
    lang = rb.clean(language or "en", 20).lower()
    return {
        "ok": True, "audio_seconds": sec, "words": n,
        "words_per_second": _round(rate, 2),
        "language": lang,
        "warnings": (["words per second above 5: check the transcript"] if rate > 5
                     else []),
        "steps": ["normalise audio and text first",
                  "use a pronunciation dictionary for names",
                  "keep the TextGrid/JSON next to the audio"],
        "verdict": "alignment plan ready"}


# =========================================================================== #
# talking-head
# =========================================================================== #
def talking_head_plan(video_seconds: float = 0.0, resolution: int = 0,
                      device: str = "") -> Dict[str, Any]:
    """Plan a talking-head video pipeline and its real render budget."""
    sec = max(0.0, _num(video_seconds, 0.0))
    if sec <= 0:
        return _missing("video_seconds",
                        {"video_seconds": 30, "resolution": 512, "device": "gpu"})
    res = max(64, _int(resolution, 0) or 512)
    dev = rb.clean(device or "gpu", 20).lower()
    per_frame = (res / 512.0) ** 2 * (0.15 if dev == "gpu" else 2.0)
    frames = sec * 25
    return {
        "ok": True, "video_seconds": sec, "resolution": res, "device": dev,
        "frames": int(frames),
        "render_minutes": _round(frames * per_frame / 60.0, 1),
        "pipeline": ["detect and crop the face",
                     "drive the lips from the audio",
                     "composite back and encode"],
        "rules": ["only with the consent of the person depicted",
                  "mark synthetic video when publishing",
                  "never use it to impersonate someone"],
        "verdict": "~%.1f min render for %.0fs" % (frames * per_frame / 60.0, sec)}


def lip_sync_plan(video_seconds: float = 0.0, audio_seconds: float = 0.0,
                  resolution: int = 0) -> Dict[str, Any]:
    """Plan lip-sync (Wav2Lip-class): alignment, truncation and consent."""
    v = max(0.0, _num(video_seconds, 0.0))
    a = max(0.0, _num(audio_seconds, 0.0))
    if v <= 0 or a <= 0:
        return _missing("video_seconds and audio_seconds",
                        {"video_seconds": 20, "audio_seconds": 25,
                         "resolution": 96})
    res = max(64, _int(resolution, 0) or 96)
    mismatch = abs(v - a)
    warnings = []
    if mismatch > 0.5:
        warnings.append("audio and video differ by %.1fs: trim to the shorter" % mismatch)
    return {
        "ok": True, "video_seconds": v, "audio_seconds": a, "resolution": res,
        "usable_seconds": min(v, a),
        "warnings": warnings,
        "consent_required": True,
        "steps": ["detect the face in every frame",
                  "drive it with the phoneme/audio features",
                  "blend back at the original resolution",
                  "watch for frame-to-frame jitter"],
        "verdict": "lip-sync plan ready (consent required)"}


def portrait_plan(portraits: int = 0, output_seconds: float = 0.0,
                  device: str = "") -> Dict[str, Any]:
    """Plan portrait animation (LivePortrait/SadTalker) including consent checks."""
    n = max(0, _int(portraits, 0))
    sec = max(0.0, _num(output_seconds, 0.0))
    if n <= 0 or sec <= 0:
        return _missing("portraits and output_seconds",
                        {"portraits": 1, "output_seconds": 15, "device": "gpu"})
    dev = rb.clean(device or "gpu", 20).lower()
    per_sec = 0.3 if dev == "gpu" else 3.0
    return {
        "ok": True, "portraits": n, "output_seconds": sec, "device": dev,
        "render_minutes": _round(n * sec * per_sec / 60.0, 1),
        "consent_required": True,
        "hard_rules": ["the depicted person must consent in writing",
                       "no public-figure impersonation",
                       "label the output as synthetic",
                       "store the source portrait only as long as needed"],
        "verdict": "portrait plan ready (consent required)"}


__all__ = [
    "model_zoo_plan", "tracking_plan", "embedding_plan", "face_pipeline_plan",
    "tiling_plan",
    "asr_plan", "tts_plan", "wakeword_plan", "voice_assistant_plan",
    "alignment_plan_speech",
    "talking_head_plan", "lip_sync_plan", "portrait_plan",
]
