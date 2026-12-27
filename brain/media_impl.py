"""Media + graph-analytics implementations (house code, stdlib only).

Behind #741-#800 of Hassan's second list: librosa, pydub, torchaudio, Demucs,
Spleeter, Basic Pitch, Essentia, AudioCraft, Stable Audio Tools, YuE, ACE-Step,
DiffRhythm, Fish Speech, F5-TTS, Kaldi, ESPnet (audio/speech); FFmpeg, MoviePy,
ffmpeg-python, PyAV, RIFE, Video2X, PySceneDetect, auto-editor, OpenShot,
Shotcut, Remotion, Revideo, Manim, Motion Canvas (video); Pillow, ImageMagick,
libvips, sharp, scikit-image, Albumentations, Kornia, rembg, Real-ESRGAN,
GFPGAN, CodeFormer (image); Mutagen, beets, MusicBrainz Picard, Navidrome,
Jellyfin (music library); NetworkX, python-igraph, PyTorch Geometric, DGL,
Gephi, Sigma.js, Cytoscape.js, vis-network, cuGraph, NetworKit, SNAP, OGB,
GraphScope (graph analytics).

No ffmpeg process, no GPU, no model: real signal statistics, real transcode /
render / asset maths, and real graph algorithms (components, PageRank, degree
centrality, label propagation, link prediction).
"""
from __future__ import annotations

import math
import re
from typing import Any, Dict, List, Tuple

from brain import repo_bridge as rb


def _as_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    return [value]


def _num(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except Exception:
        return default


def _edges(pairs: Any) -> List[Tuple[str, str]]:
    out: List[Tuple[str, str]] = []
    for edge in _as_list(pairs):
        if isinstance(edge, dict):
            a = rb.clean(edge.get("from") or edge.get("src") or edge.get("source"), 60)
            b = rb.clean(edge.get("to") or edge.get("dst") or edge.get("target"), 60)
        elif isinstance(edge, (list, tuple)) and len(edge) >= 2:
            a, b = rb.clean(edge[0], 60), rb.clean(edge[1], 60)
        else:
            parts = re.split(r"\s*(?:->|--|,)\s*", rb.clean(edge, 160))
            a, b = (parts + ["", ""])[0], (parts + ["", ""])[1]
        if a and b:
            out.append((a, b))
    return out


# =========================================================================== #
# audio (librosa, pydub, Demucs, Spleeter, F5-TTS, Fish Speech, Kaldi, ESPnet)
# =========================================================================== #
def audio_features(samples: Any, sr: int = 16000) -> Dict[str, Any]:
    """Signal statistics on a raw sample list: RMS, peak, ZCR, silence, tempo."""
    xs = [_num(s, 0.0) for s in _as_list(samples)]
    if len(xs) < 16:
        return {"ok": False, "error": "at least 16 samples required",
                "example": {"samples": [0.0, 0.5, -0.5, 0.1], "sr": 16000}}
    rate = max(1, int(sr or 16000))
    peak = max(abs(x) for x in xs)
    rms = math.sqrt(sum(x * x for x in xs) / len(xs))
    zcr = sum(1 for i in range(1, len(xs)) if (xs[i - 1] >= 0) != (xs[i] >= 0)) / len(xs)
    silence_threshold = max(0.001, peak * 0.05)
    silent = sum(1 for x in xs if abs(x) < silence_threshold)
    db = 20 * math.log10(rms / peak) if peak > 0 and rms > 0 else -120.0
    # energy envelope -> crude tempo via autocorrelation of frame energy
    frame = max(1, rate // 50)                     # 20 ms frames
    energy = [sum(x * x for x in xs[i:i + frame]) / frame
              for i in range(0, max(1, len(xs) - frame), frame)]
    tempo = None
    if len(energy) > 8:
        mean_e = sum(energy) / len(energy)
        centred = [e - mean_e for e in energy]
        best_lag, best = 0, 0.0
        for lag in range(2, min(40, len(centred) // 2)):
            score = sum(centred[i] * centred[i + lag] for i in range(len(centred) - lag))
            if score > best:
                best, best_lag = score, lag
        if best_lag:
            tempo = round(60.0 * (rate / frame) / best_lag, 1)
    return {"ok": True, "samples": len(xs), "sample_rate": rate,
            "duration_s": round(len(xs) / rate, 4),
            "peak": round(peak, 4), "rms": round(rms, 4),
            "crest_factor_db": round(-db, 2),
            "zero_crossing_rate": round(zcr, 4),
            "silence_pct": round(100 * silent / len(xs), 2),
            "tempo_bpm_estimate": tempo,
            "verdict": "speech-like" if 0.02 < zcr < 0.25 else "tonal or noisy"}


def stem_plan(tracks: Any) -> Dict[str, Any]:
    """Plan source separation (Demucs/Spleeter style): stems, models, chunks."""
    rows = []
    for item in _as_list(tracks):
        if isinstance(item, dict):
            rows.append({"name": rb.clean(item.get("name") or item.get("file"), 160),
                         "duration_s": _num(item.get("duration_s"), 180.0),
                         "sr": int(item.get("sr") or 44100)})
        else:
            rows.append({"name": rb.clean(item, 160), "duration_s": 180.0, "sr": 44100})
    rows = [r for r in rows if r["name"]]
    if not rows:
        return {"ok": False, "error": "tracks required",
                "example": {"tracks": [{"name": "song.wav", "duration_s": 210}]}}
    stems = ["vocals", "drums", "bass", "other"]
    plan = []
    for row in rows:
        chunk = 30.0
        plan.append({"track": row["name"], "stems": stems,
                     "model": "htdemucs (4 stems, best quality) or spleeter 5-stem",
                     "chunk_s": chunk,
                     "chunks": max(1, math.ceil(row["duration_s"] / chunk)),
                     "overlap_s": 2,
                     "device": "CPU is fine; GPU halves the time",
                     "out_format": "wav 16-bit (keep lossless before any EQ)"})
    return {"ok": True, "tracks": len(plan), "plan": plan,
            "estimate_minutes": round(sum(r["duration_s"] for r in rows) / 60 * 1.2, 1),
            "verdict": "separation plan ready"}


def tts_plan(text: str, language: str = "en", voice: str = "") -> Dict[str, Any]:
    """Plan a speech synthesis job: chunking, duration and prosody notes."""
    body = rb.clean(text, 20000)
    if not body.strip():
        return {"ok": False, "error": "text required"}
    words = len(re.findall(r"\S+", body))
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", body) if s.strip()]
    chars = len(body)
    seconds = round(words / 2.6, 1)          # ~155 wpm reading pace
    chunks = []
    current = ""
    for sentence in sentences or [body]:
        if len(current) + len(sentence) > 600:
            chunks.append(current.strip())
            current = sentence
        else:
            current += " " + sentence
    if current.strip():
        chunks.append(current.strip())
    return {"ok": True, "language": rb.clean(language, 12) or "en",
            "voice": rb.clean(voice, 60) or "default",
            "chars": chars, "words": words, "sentences": len(sentences),
            "estimated_seconds": seconds,
            "chunks": len(chunks), "chunk_chars": [len(c) for c in chunks][:20],
            "prosody": ["split on sentence boundaries only",
                        "normalise numbers, dates and abbreviations first",
                        "fix pronunciation of names with a lexicon"],
            "output": "wav 24 kHz mono (master), mp3 128 kbps (delivery)",
            "verdict": "plan ready (~%.0fs of audio)" % seconds}


def asr_plan(audio_meta: Any) -> Dict[str, Any]:
    """Plan transcription: required format, chunking, diarisation and quality."""
    info = audio_meta if isinstance(audio_meta, dict) else {}
    duration = _num(info.get("duration_s"), 0.0)
    sr = int(info.get("sample_rate") or 0)
    if not duration:
        return {"ok": False, "error": "duration_s required",
                "example": {"duration_s": 600, "sample_rate": 44100}}
    resample = sr != 16000
    chunk = 30
    return {"ok": True, "duration_s": round(duration, 1),
            "resample_needed": resample, "target_sr": 16000,
            "preprocess": ["downmix to mono", "high-pass at 80 Hz",
                           "loudness normalise to -16 LUFS"],
            "chunk_s": chunk, "chunks": max(1, math.ceil(duration / chunk)),
            "diarisation": "enable when more than one speaker is expected",
            "timestamps": "word-level for subtitles, segment-level otherwise",
            "expected_wer": "5-15% clean speech, 20-40% noisy/telephone",
            "verdict": "plan ready for %.0f minutes" % (duration / 60)}


# =========================================================================== #
# video (FFmpeg, MoviePy, PyAV, RIFE, PySceneDetect, Remotion, Manim)
# =========================================================================== #
def transcode_plan(media: Any) -> Dict[str, Any]:
    """Plan a transcode: codec, resolution/bitrate ladder and output size."""
    info = media if isinstance(media, dict) else {}
    width = int(info.get("width") or 1920)
    height = int(info.get("height") or 1080)
    fps = _num(info.get("fps"), 30.0)
    duration = _num(info.get("duration_s"), 60.0)
    if duration <= 0:
        return {"ok": False, "error": "duration_s required",
                "example": {"width": 1920, "height": 1080, "fps": 30, "duration_s": 120}}
    pixels = width * height
    # H.264 CRF-guided bitrate heuristic (bits per pixel per frame)
    factor = 0.07
    video_kbps = pixels * fps * factor / 1000.0
    audio_kbps = 128
    size_mb = (video_kbps + audio_kbps) * duration / 8 / 1024
    ladder = []
    for label, scale in (("2160p", 1.0), ("1080p", 0.5), ("720p", 0.2222), ("480p", 0.1111)):
        h = int(round(height * scale / 2) * 2)
        w = int(round(width * scale / 2) * 2)
        if h > height:
            continue
        kbps = (w * h) * fps * factor / 1000.0
        ladder.append({"label": label, "size": "%dx%d" % (w, h),
                       "video_kbps": int(kbps),
                       "estimated_mb": round((kbps + audio_kbps) * duration / 8 / 1024, 1)})
    return {"ok": True, "source": "%dx%d@%.0f" % (width, height, fps),
            "duration_s": duration,
            "recommended": {"video_codec": "libx264 (compat) or libx265 (half size)",
                            "crf": 20, "preset": "medium",
                            "pixel_format": "yuv420p (required for browsers)",
                            "audio_codec": "aac 128k stereo",
                            "faststart": "-movflags +faststart for web streaming"},
            "estimated_mb": round(size_mb, 1), "ladder": ladder,
            "verdict": "plan ready (~%.0f MB)" % size_mb}


def scene_split(metadata: Any, threshold: float = 27.0) -> Dict[str, Any]:
    """Plan scene detection (PySceneDetect style) from clip metadata."""
    info = metadata if isinstance(metadata, dict) else {}
    duration = _num(info.get("duration_s"), 0.0)
    fps = _num(info.get("fps"), 30.0)
    if duration <= 0:
        return {"ok": False, "error": "duration_s required"}
    cut = rb.clamp(_num(threshold, 27.0), 1.0, 100.0, 27.0)
    # heuristic: a cut roughly every 4-8 s in edited material
    expected = max(1, int(duration / 6))
    return {"ok": True, "duration_s": duration, "fps": fps,
            "threshold": cut, "detector": "content-aware (or adaptive) with fade handling",
            "min_scene_len_s": 1.0,
            "expected_scenes": expected,
            "outputs": ["scene list (start/end frames)", "one clip per scene",
                        "keyframe thumbnails for review"],
            "tuning": "lower the threshold for slow dissolves, raise it for flashes",
            "verdict": "~%d scene(s) expected" % expected}


def render_plan(render_spec: Any) -> Dict[str, Any]:
    """Plan a render (Remotion/Manim/Motion Canvas): frames, size and time."""
    info = render_spec if isinstance(render_spec, dict) else {}
    width = int(info.get("width") or 1920)
    height = int(info.get("height") or 1080)
    fps = max(1, int(info.get("fps") or 30))
    duration = _num(info.get("duration_s"), 0.0)
    if duration <= 0:
        return {"ok": False, "error": "duration_s required",
                "example": {"width": 1920, "height": 1080, "fps": 30, "duration_s": 30}}
    frames = int(duration * fps)
    seconds_per_frame = 0.08 if width * height <= 1920 * 1080 else 0.2
    raw_gb = frames * width * height * 3 / (1024 ** 3)
    return {"ok": True, "resolution": "%dx%d" % (width, height), "fps": fps,
            "duration_s": duration, "frames": frames,
            "estimated_render_minutes": round(frames * seconds_per_frame / 60, 1),
            "raw_frames_gb": round(raw_gb, 2),
            "tips": ["render to a lossless intermediate, encode once at the end",
                     "cache deterministic layers",
                     "split long renders into segments and concat"],
            "verdict": "%d frames, ~%.0f min" % (frames, frames * seconds_per_frame / 60)}


# =========================================================================== #
# image (Pillow, libvips, sharp, scikit-image, rembg, Real-ESRGAN, GFPGAN)
# =========================================================================== #
def image_plan(specs: Any) -> Dict[str, Any]:
    """Plan image operations and output sizes from source dimensions."""
    rows = []
    for item in _as_list(specs):
        if isinstance(item, dict):
            rows.append({"name": rb.clean(item.get("name") or item.get("file"), 160),
                         "width": int(item.get("width") or 0),
                         "height": int(item.get("height") or 0),
                         "target_width": int(item.get("target_width") or 0)})
        else:
            rows.append({"name": rb.clean(item, 160), "width": 0, "height": 0,
                         "target_width": 0})
    rows = [r for r in rows if r["name"]]
    if not rows:
        return {"ok": False, "error": "specs required",
                "example": {"specs": [{"name": "a.jpg", "width": 4000, "height": 3000,
                                       "target_width": 1200}]}}
    plan = []
    total_mb = 0.0
    for row in rows:
        target = row["target_width"] or row["width"] or 1200
        ratio = target / (row["width"] or target)
        height = int(row["height"] * ratio) if row["height"] else 0
        jpeg_mb = (target * max(1, height)) * 0.5 / 1024 / 1024      # ~0.5 byte/px
        total_mb += jpeg_mb
        plan.append({"file": row["name"], "resize_to": "%dx%d" % (target, height),
                     "ops": ["auto-orient (EXIF)", "strip metadata for web",
                             "resize with Lanczos", "convert to sRGB"],
                     "formats": {"avif": "best compression", "webp": "safe default",
                                 "jpeg": "compatibility"},
                     "estimated_mb": round(jpeg_mb, 2)})
    return {"ok": True, "images": len(plan), "plan": plan,
            "total_estimated_mb": round(total_mb, 2),
            "verdict": "plan ready"}


def enhance_plan(image_meta: Any) -> Dict[str, Any]:
    """Plan upscale/restore: scale, tiles, VRAM and quality expectations."""
    info = image_meta if isinstance(image_meta, dict) else {}
    width = int(info.get("width") or 0)
    height = int(info.get("height") or 0)
    scale = rb.clamp(_num(info.get("scale"), 2.0), 1.0, 8.0, 2.0)
    if not width or not height:
        return {"ok": False, "error": "width and height required",
                "example": {"width": 640, "height": 480, "scale": 4}}
    out_w, out_h = int(width * scale), int(height * scale)
    tiles = max(1, math.ceil(out_w / 512) * math.ceil(out_h / 512))
    vram_gb = round(1.5 + (512 * 512 * 3 * 4) / (1024 ** 3) * 2, 2)
    return {"ok": True, "input": "%dx%d" % (width, height),
            "output": "%dx%d" % (out_w, out_h), "scale": scale,
            "tiles": tiles, "tile_px": 512, "overlap_px": 16,
            "vram_estimate_gb": vram_gb,
            "pipeline": ["denoise first (if noisy)", "upscale (Real-ESRGAN x4)",
                         "face restore only when faces are detected (GFPGAN/CodeFormer)",
                         "sharpen last, lightly"],
            "expectation": "detail is invented above 4x — always keep the original",
            "verdict": "%d tile(s), ~%.1f GB VRAM" % (tiles, vram_gb)}


def augment_plan(dataset: Any) -> Dict[str, Any]:
    """Plan an augmentation pipeline with the multiplication factor."""
    info = dataset if isinstance(dataset, dict) else {}
    images = int(info.get("images") or 0)
    classes = int(info.get("classes") or 0)
    if not images:
        return {"ok": False, "error": "images count required",
                "example": {"images": 5000, "classes": 12, "copies": 4}}
    copies = max(1, int(info.get("copies") or 4))
    pipeline = [
        {"op": "random crop + resize", "why": "translation invariance", "prob": 1.0},
        {"op": "horizontal flip", "why": "mirror symmetry (skip for text/medical)",
         "prob": 0.5},
        {"op": "colour jitter", "why": "lighting robustness", "prob": 0.7},
        {"op": "rotation +-10 deg", "why": "camera tilt", "prob": 0.4},
        {"op": "cutout/erasing", "why": "occlusion robustness", "prob": 0.3},
    ]
    return {"ok": True, "images": images, "classes": classes, "copies": copies,
            "resulting_images": images * copies, "pipeline": pipeline,
            "rules": ["augment the training split only, never validation/test",
                      "keep a held-out copy of the original data",
                      "seeded transforms so a run is reproducible"],
            "verdict": "%d -> %d images" % (images, images * copies)}


# =========================================================================== #
# music library (Mutagen, beets, Picard, Navidrome, Jellyfin)
# =========================================================================== #
_CANON_TAGS = ("artist", "albumartist", "album", "title", "tracknumber",
               "discnumber", "date", "genre", "composer")


def tag_plan(files: Any) -> Dict[str, Any]:
    """Plan a library tagging pass: canonical fields, gaps and dedupe keys."""
    rows = []
    for item in _as_list(files):
        if isinstance(item, dict):
            rows.append({"file": rb.clean(item.get("file") or item.get("path"), 200),
                         "tags": {rb.clean(k, 40).lower(): v
                                  for k, v in (item.get("tags") or {}).items()}})
        else:
            rows.append({"file": rb.clean(item, 200), "tags": {}})
    rows = [r for r in rows if r["file"]]
    if not rows:
        return {"ok": False, "error": "files required",
                "example": {"files": [{"file": "a.flac", "tags": {"artist": "X"}}]}}
    gaps: Dict[str, int] = {}
    for row in rows:
        for tag in _CANON_TAGS:
            if not row["tags"].get(tag):
                gaps[tag] = gaps.get(tag, 0) + 1
    plan = [{"file": r["file"], "missing": [t for t in _CANON_TAGS if not r["tags"].get(t)],
             "dedupe_key": "artist|album|disc|track|title".lower()}
            for r in rows]
    return {"ok": True, "files": len(rows), "canonical_tags": list(_CANON_TAGS),
            "missing_by_tag": gaps, "plan": plan[:40],
            "policy": "look up MusicBrainz once, write tags, never rename without a backup",
            "verdict": ("complete" if not gaps else "%d tag gap(s) across the library"
                        % sum(gaps.values()))}


def library_scan(library: Any) -> Dict[str, Any]:
    """Inventory a music library: formats, bitrates, durations, duplicates."""
    rows = []
    for item in _as_list(library):
        if isinstance(item, dict):
            rows.append({"file": rb.clean(item.get("file") or item.get("path"), 200),
                         "format": rb.clean(item.get("format"), 10).lower(),
                         "kbps": int(item.get("kbps") or 0),
                         "duration_s": _num(item.get("duration_s"), 0.0)})
        else:
            rows.append({"file": rb.clean(item, 200), "format": "", "kbps": 0,
                         "duration_s": 0.0})
    rows = [r for r in rows if r["file"]]
    if not rows:
        return {"ok": False, "error": "library files required",
                "example": {"library": [{"file": "a.flac", "format": "flac", "kbps": 900}]}}
    by_format: Dict[str, int] = {}
    total_s = 0.0
    lossy = 0
    for row in rows:
        by_format[row["format"] or "unknown"] = by_format.get(row["format"] or "unknown", 0) + 1
        total_s += row["duration_s"]
        if row["format"] in ("mp3", "aac", "m4a", "ogg", "opus") and row["kbps"] and row["kbps"] < 256:
            lossy += 1
    names = [r["file"].rsplit("/", 1)[-1].lower() for r in rows]
    dupes = len(names) - len(set(names))
    return {"ok": True, "tracks": len(rows), "by_format": by_format,
            "total_hours": round(total_s / 3600, 2),
            "low_bitrate": lossy, "duplicate_names": dupes,
            "advice": ["keep one lossless master per album",
                       "convert to opus 128k for mobile",
                       "store a library manifest so rescans are cheap"],
            "verdict": "%d track(s), %.1f hour(s)" % (len(rows), total_s / 3600)}


# =========================================================================== #
# graph analytics (NetworkX, igraph, PyG, DGL, Gephi, cuGraph, SNAP, …)
# =========================================================================== #
def _adjacency(pairs: List[Tuple[str, str]], directed: bool = False) -> Dict[str, set]:
    graph: Dict[str, set] = {}
    for a, b in pairs:
        graph.setdefault(a, set()).add(b)
        graph.setdefault(b, graph.get(b, set()))
        if not directed:
            graph[b].add(a)
    return graph


def graph_stats(edges: Any, directed: bool = False) -> Dict[str, Any]:
    """Nodes, edges, density, degree distribution and connected components."""
    pairs = _edges(edges)
    if not pairs:
        return {"ok": False, "error": "edges required",
                "example": {"edges": [["a", "b"], ["b", "c"]]}}
    graph = _adjacency(pairs, directed)
    n = len(graph)
    degrees = {node: len(nbrs) for node, nbrs in graph.items()}
    max_edges = n * (n - 1) / (1 if directed else 2)
    # components (undirected view)
    seen, components = set(), []
    for node in graph:
        if node in seen:
            continue
        stack, comp = [node], []
        while stack:
            cur = stack.pop()
            if cur in seen:
                continue
            seen.add(cur)
            comp.append(cur)
            stack.extend(graph.get(cur, ()))
        components.append(comp)
    top = sorted(degrees.items(), key=lambda kv: -kv[1])[:5]
    return {"ok": True, "nodes": n, "edges": len(pairs), "directed": directed,
            "density": round(len(pairs) / max_edges, 6) if max_edges else 0.0,
            "avg_degree": round(sum(degrees.values()) / max(1, n), 3),
            "max_degree": max(degrees.values()) if degrees else 0,
            "hubs": [{"node": k, "degree": v} for k, v in top],
            "components": len(components),
            "largest_component": max((len(c) for c in components), default=0),
            "isolated": sum(1 for d in degrees.values() if d == 0),
            "verdict": "%d node(s), %d edge(s), %d component(s)" % (n, len(pairs), len(components))}


def centrality(edges: Any, top_k: int = 5, iterations: int = 30) -> Dict[str, Any]:
    """Degree centrality + PageRank (power iteration) — the workhorse ranking."""
    pairs = _edges(edges)
    graph = _adjacency(pairs, directed=True)
    if not graph:
        return {"ok": False, "error": "edges required"}
    n = len(graph)
    damping = 0.85
    rank = {node: 1.0 / n for node in graph}
    out_degree = {node: max(1, len(graph[node])) for node in graph}
    for _ in range(max(5, min(int(iterations or 30), 100))):
        fresh = {}
        dangling = sum(rank[node] for node in graph if not graph[node])
        for node in graph:
            incoming = sum(rank[src] / out_degree[src]
                           for src in graph if node in graph[src])
            fresh[node] = (1 - damping) / n + damping * (incoming + dangling / n)
        rank = fresh
    in_degree = {node: sum(1 for src in graph if node in graph[src]) for node in graph}
    order = sorted(rank.items(), key=lambda kv: -kv[1])[: max(1, min(int(top_k or 5), 30))]
    return {"ok": True, "nodes": n, "iterations": iterations,
            "pagerank": [{"node": k, "score": round(v, 6)} for k, v in order],
            "top_in_degree": sorted(({"node": k, "in_degree": v} for k, v in in_degree.items()),
                                    key=lambda r: -r["in_degree"])[:5],
            "verdict": "top node: %s" % (order[0][0] if order else "n/a")}


def community_detect(edges: Any, iterations: int = 10) -> Dict[str, Any]:
    """Label-propagation communities (simple, deterministic ordering)."""
    pairs = _edges(edges)
    graph = _adjacency(pairs)
    if not graph:
        return {"ok": False, "error": "edges required"}
    labels = {node: node for node in sorted(graph)}
    for _ in range(max(1, min(int(iterations or 10), 50))):
        changed = False
        for node in sorted(graph):
            counts: Dict[str, int] = {}
            for nbr in graph[node]:
                counts[labels[nbr]] = counts.get(labels[nbr], 0) + 1
            if not counts:
                continue
            best = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
            if labels[node] != best:
                labels[node] = best
                changed = True
        if not changed:
            break
    groups: Dict[str, List[str]] = {}
    for node, label in labels.items():
        groups.setdefault(label, []).append(node)
    communities = sorted(groups.values(), key=lambda c: -len(c))
    modularity = 0.0
    m = len(pairs) or 1
    for community in communities:
        inside = sum(1 for a, b in pairs if a in community and b in community)
        degree_sum = sum(len(graph[n]) for n in community)
        modularity += inside / m - (degree_sum / (2 * m)) ** 2
    return {"ok": True, "nodes": len(graph), "communities": len(communities),
            "sizes": [len(c) for c in communities][:20],
            "largest": communities[0][:20] if communities else [],
            "modularity": round(modularity, 4),
            "verdict": "%d community(ies)" % len(communities)}


def link_prediction(edges: Any, top_k: int = 10) -> Dict[str, Any]:
    """Score likely missing links with Jaccard and common-neighbour counts."""
    pairs = _edges(edges)
    graph = _adjacency(pairs)
    if len(graph) < 3:
        return {"ok": False, "error": "at least 3 nodes required"}
    def _jaccard(a: str, b: str) -> Tuple[float, int]:
        common = graph[a] & graph[b]
        union = graph[a] | graph[b]
        return (len(common) / len(union) if union else 0.0), len(common)
    candidates = []
    nodes = sorted(graph)
    for i, a in enumerate(nodes):
        for b in nodes[i + 1:]:
            if b in graph[a]:
                continue
            score, common = _jaccard(a, b)
            if score > 0:
                candidates.append({"a": a, "b": b, "jaccard": round(score, 4),
                                   "common_neighbours": common})
    candidates.sort(key=lambda c: (-c["jaccard"], -c["common_neighbours"], c["a"], c["b"]))
    top = candidates[: max(1, min(int(top_k or 10), 50))]
    return {"ok": True, "nodes": len(nodes), "candidates": len(candidates),
            "predicted_links": top,
            "verdict": "%d candidate link(s)" % len(top)}


__all__ = ["audio_features", "stem_plan", "tts_plan", "asr_plan",
           "transcode_plan", "scene_split", "render_plan",
           "image_plan", "enhance_plan", "augment_plan",
           "tag_plan", "library_scan",
           "graph_stats", "centrality", "community_detect", "link_prediction"]