# -*- coding: utf-8 -*-
r"""Video VL Layer — native stdlib port of 6 video / vision-language repos.

Upstreams (verbatim LICENSE + ORIGIN in ``external/video_vl/``):
  * QwenLM/Qwen3-VL                — Apache-2.0 (vision-language model)
  * PKU-YuanGroup/Video-LLaVA      — Apache-2.0 (video LLM)
  * LLaVA-VL/LLaVA-NeXT            — Apache-2.0 (image LLM)
  * DAMO-NLP-SG/VideoLLaMA3        — Apache-2.0 (video LLM)
  * OpenGVLab/InternVL             — MIT (vision-language model)
  * NVIDIA-AI-Blueprints/video-search-and-summarization — licensed corpus

Reconstruction 2026-11-30, repos #33-#38 of Hassan's 87-repo list.
Ported pattern: deterministic frame sampling, structured tag → caption
templates, hash-embedded clip index + cosine search, extractive video
summarization, and visual QA — all over caller-supplied JSON, no network and
no model weights. An external model can be injected explicitly by the caller.
Never raises.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import time
from typing import Any, Callable

_VERSION = "1.0.0"
_UPSTREAMS = (
    "QwenLM/Qwen3-VL", "PKU-YuanGroup/Video-LLaVA", "LLaVA-VL/LLaVA-NeXT",
    "DAMO-NLP-SG/VideoLLaMA3", "OpenGVLab/InternVL",
    "NVIDIA-AI-Blueprints/video-search-and-summarization",
)
_LICENSE = "mixed (Apache-2.0 + MIT)"

_BASE = os.environ.get(
    "OKTIMAS_VIDEO_VL_DIR",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"),
)
_AUDIT = os.path.join(_BASE, "video_vl_audit.jsonl")
_INDEX = os.path.join(_BASE, "video_vl_index.json")

_SECRET_RE = re.compile(
    r"(sk-[A-Za-z0-9_\-]{8,}|ghp_[A-Za-z0-9]{8,}|AKIA[A-Z0-9]{8,}"
    r"|Bearer\s+[A-Za-z0-9._\-]{8,}"
    r"|(?:api[_-]?key|token|secret)=[A-Za-z0-9._\-]{8,})",
    re.IGNORECASE,
)
_URL_RE = re.compile(r"^(https?|ftp|file|ws|wss)://", re.IGNORECASE)
_TOKEN_RE = re.compile(r"[^\W\d_]+|\d+", re.UNICODE)


def _redact(value: Any) -> str:
    return _SECRET_RE.sub(lambda m: m.group(0)[:4] + "***MASKED***", str(value))[:300]


def _text(value: Any, limit: int = 20000) -> str:
    s = str(value or "")
    if len(s) > limit:
        raise ValueError(f"input too long (max {limit})")
    if _URL_RE.match(s.strip()):
        raise ValueError("URL input rejected")
    if ".." in s and len(s) < 512:
        raise ValueError("path-like input rejected")
    return s


def _stamp() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def _write_json(path: str, payload: Any) -> None:
    os.makedirs(_BASE, exist_ok=True)
    fd, tmp = __import__("tempfile").mkstemp(prefix=".vv_", dir=_BASE)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False, sort_keys=True)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def _append(row: dict[str, Any]) -> None:
    try:
        os.makedirs(_BASE, exist_ok=True)
        with open(_AUDIT, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    except OSError:
        pass


def _audit(act: str, detail: Any = "") -> None:
    body = {"ts": _stamp(), "act": _redact(act)[:80], "d": _redact(detail)}
    _append(dict(body, hash=hashlib.sha256(
        json.dumps(body, sort_keys=True).encode("utf-8")).hexdigest()))


def _ok(op: str, **kw: Any) -> dict[str, Any]:
    out = {"ok": True, "op": op}
    out.update(kw)
    return out


def _err(op: str, reason: str) -> dict[str, Any]:
    return {"ok": False, "op": op, "error": _redact(reason)}


def _load_index() -> dict[str, Any]:
    try:
        with open(_INDEX, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        if isinstance(data, dict) and isinstance(data.get("clips"), list):
            return data
    except (OSError, ValueError):
        pass
    return {"version": _VERSION, "clips": []}


def sample_frames(duration: float, fps: float = 1.0,
                  limit: int = 64) -> dict[str, Any]:
    """Deterministic frame-timestamp sampler (t = 0 .. duration)."""
    d = float(duration)
    if not (0.0 < d <= 86400.0):
        raise ValueError("duration must be 0 < d <= 86400")
    rate = float(fps)
    if not (0.01 <= rate <= 120.0):
        raise ValueError("fps must be 0.01-120")
    cap = int(limit)
    if not (1 <= cap <= 512):
        raise ValueError("limit must be 1-512")
    step = 1.0 / rate
    stamps = []
    t = 0.0
    while t < d and len(stamps) < cap:
        stamps.append(round(t, 3))
        t += step
    if not stamps:
        stamps = [0.0]
    return {"duration": d, "fps": rate, "count": len(stamps),
            "timestamps": stamps}


def _tags(value: Any) -> dict[str, Any]:
    if isinstance(value, str):
        value = json.loads(_text(value))
    if not isinstance(value, dict):
        raise ValueError("tags must be a JSON object")
    out: dict[str, Any] = {}
    for key in ("scene", "objects", "actions", "text", "mood"):
        raw = value.get(key, "")
        if isinstance(raw, (list, tuple)):
            items = [_text(x, 120) for x in raw[:32]]
            out[key] = [x for x in items if x]
        else:
            out[key] = _text(raw, 200)
    return out


def caption(tags: Any, style: str = "brief",
            model: Callable[[dict[str, Any]], str] | None = None) -> dict[str, Any]:
    """Structured tag → natural-language caption (Qwen/LLaVA/InternVL
    pattern). An external model callable may be injected; default is the
    deterministic local template."""
    t = _tags(tags)
    style = str(style or "brief").strip().lower()[:32]
    if model is not None:
        if not callable(model):
            raise ValueError("model must be callable")
        result = _text(model(t), 2000)
        source = "injected"
    else:
        scene = t.get("scene") or "a scene"
        objects = t.get("objects") if isinstance(t.get("objects"), list) else []
        actions = t.get("actions") if isinstance(t.get("actions"), list) else []
        mood = t.get("mood") or ""
        if style in ("brief", "short"):
            result = f"{scene}"
            if objects:
                result += " with " + ", ".join(objects[:5])
            if actions:
                result += " — " + ", ".join(actions[:3])
        elif style == "detailed":
            result = f"This clip shows {scene}."
            if objects:
                result += " Visible: " + ", ".join(objects[:10]) + "."
            if actions:
                result += " Actions: " + ", ".join(actions[:5]) + "."
            if t.get("text"):
                result += " On-screen text: " + str(t["text"]) + "."
        elif style == "mood":
            result = f"{scene}"
            if mood:
                result += f", with a {mood} mood"
            result += "."
        else:
            raise ValueError("unknown caption style: " + style)
        result = _text(result, 2000)
        source = "template"
    return {"caption": result, "style": style, "source": source,
            "tags": t}


def _embed(text: str, dims: int = 64) -> list[float]:
    vec = [0.0] * dims
    for token in _TOKEN_RE.findall(text.lower()):
        h = int.from_bytes(hashlib.sha256(token.encode("utf-8")).digest()[:8],
                           "big")
        vec[h % dims] += 1.0
        vec[(h >> 32) % dims] += 0.5
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [round(v / norm, 6) for v in vec]


def _cosine(a: list[float], b: list[float]) -> float:
    return round(sum(x * y for x, y in zip(a, b)), 6)


def index_clips(clips: Any, replace: bool = True) -> dict[str, Any]:
    """Build a local hash-embedded clip index (video-search pattern)."""
    if isinstance(clips, str):
        clips = json.loads(_text(clips, 200000))
    if not isinstance(clips, list) or not clips or len(clips) > 1000:
        raise ValueError("clips must be a list of 1-1000 entries")
    state = _load_index() if not replace else {"version": _VERSION, "clips": []}
    for raw in clips:
        if not isinstance(raw, dict):
            raise ValueError("clip must be a dict")
        cid = _text(raw.get("id", ""), 64)
        if not cid:
            raise ValueError("clip id must not be empty")
        text = _text(raw.get("text", ""), 2000)
        tags = _text(raw.get("tags", ""), 500)
        payload = text + " " + tags
        state["clips"] = [c for c in state["clips"] if c["id"] != cid]
        state["clips"].append({
            "id": cid, "text": text, "tags": tags,
            "start": round(float(raw.get("start", 0.0)), 3),
            "end": round(float(raw.get("end", 0.0)), 3),
            "embedding": _embed(payload),
        })
    _write_json(_INDEX, state)
    return {"count": len(state["clips"]), "ids": [c["id"] for c in state["clips"]]}


def search(query: str, top_k: int = 5) -> dict[str, Any]:
    state = _load_index()
    q = _text(query, 500)
    if not q.strip():
        raise ValueError("query must not be empty")
    vec = _embed(q)
    ranked = []
    for clip in state["clips"]:
        ranked.append({"id": clip["id"], "score": _cosine(vec, clip["embedding"]),
                       "text": clip["text"][:300], "start": clip["start"],
                       "end": clip["end"]})
    ranked.sort(key=lambda r: (-r["score"], r["id"]))
    return {"query": q, "count": len(state["clips"]),
            "results": ranked[:max(1, min(int(top_k), 50))]}


def summarize(clips: Any, sentences: int = 3) -> dict[str, Any]:
    """Extractive summary of clip texts (video-summarization pattern)."""
    if isinstance(clips, str):
        clips = json.loads(_text(clips, 200000))
    if not isinstance(clips, list) or not clips:
        raise ValueError("clips must be a non-empty list")
    n = max(1, min(int(sentences), 20))
    parts: list[str] = []
    for raw in clips[:1000]:
        if isinstance(raw, dict):
            parts.append(_text(raw.get("text", ""), 2000))
        else:
            parts.append(_text(raw, 2000))
    candidates = [p.strip() for p in parts if p.strip()]
    if not candidates:
        raise ValueError("no clip text to summarize")
    words: dict[str, int] = {}
    for part in candidates:
        for token in set(_TOKEN_RE.findall(part.lower())):
            words[token] = words.get(token, 0) + 1
    ranked = sorted(candidates,
                    key=lambda s: (-sum(words.get(t, 0)
                                        for t in set(_TOKEN_RE.findall(s.lower()))),
                                   s))
    chosen = ranked[:n]
    return {"sentences": chosen, "count": len(chosen),
            "summary": " ".join(chosen)}


def visual_qa(question: str, model: Callable[[str, str], str] | None = None,
              top_k: int = 1) -> dict[str, Any]:
    """Retrieve the best matching clip and answer via injected model or
    deterministic extractive template."""
    q = _text(question, 500)
    hits = search(q, top_k)["results"]
    if not hits:
        return {"answer": "no indexed clips", "evidence": [], "source": "none"}
    evidence = [h["text"] for h in hits if h["text"]]
    if model is not None:
        if not callable(model):
            raise ValueError("model must be callable")
        answer = _text(model(q, " ".join(evidence)), 2000)
        source = "injected"
    else:
        answer = _text(" ".join(evidence)[:500], 2000)
        source = "extractive"
    return {"answer": answer, "evidence": hits, "source": source}


def batch(payload: Any, op: str = "caption") -> dict[str, Any]:
    if isinstance(payload, str):
        payload = json.loads(_text(payload, 200000))
    if not isinstance(payload, list) or not payload or len(payload) > 100:
        raise ValueError("batch needs a list of 1-100 items")
    out = []
    for item in payload:
        try:
            if op == "caption":
                r = caption(item)
                summary = {"caption": r["caption"]}
            elif op == "frames":
                r = sample_frames(float(item))
                summary = {"frames": r["count"]}
            else:
                raise ValueError("unknown batch op: " + op)
            out.append({"ok": True, **summary})
        except Exception as exc:
            out.append({"ok": False, "error": _redact(str(exc))})
    return {"op": op, "count": len(out), "results": out}


def events(limit: int = 20) -> dict[str, Any]:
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
    return {"ok": True, "op": "events", "events": rows[-limit:],
            "count": min(len(rows), limit)}


def stats() -> dict[str, Any]:
    return _ok("stats", version=_VERSION, upstreams=list(_UPSTREAMS),
               license=_LICENSE, indexed=len(_load_index()["clips"]),
               index_file=_INDEX)


def clean(confirm: str = "") -> dict[str, Any]:
    if confirm != "CLEAN ALL":
        return _err("clean", "confirm must be 'CLEAN ALL'")
    for path in (_AUDIT, _INDEX):
        try:
            os.unlink(path)
        except OSError:
            pass
    _audit("clean", "index + audit reset")
    return _ok("clean", cleaned=True)


def tool_video_vl(op: str = "check", tags: Any = None, clips: Any = None,
                  query: str = "", question: str = "", duration: float = 0.0,
                  fps: float = 1.0, limit: int = 64, top_k: int = 5,
                  style: str = "brief", sentences: int = 3,
                  batch_op: str = "caption", confirm: str = "",
                  event_limit: int = 20) -> dict[str, Any]:
    """Video VL dispatcher — never raises, always returns a dict."""
    op = str(op or "check").strip().lower().replace("-", "_")
    try:
        if op in ("check", "version"):
            return _ok(op, version=_VERSION, upstreams=list(_UPSTREAMS),
                       license=_LICENSE)
        if op in ("sample_frames", "frames"):
            r = sample_frames(duration, fps, limit)
            _audit("frames", f"count={r['count']}")
            return _ok("frames", count=r["count"], timestamps=r["timestamps"])
        if op in ("caption", "describe"):
            r = caption(tags if tags is not None else clips, style)
            _audit("caption", f"style={style}")
            return _ok("caption", caption=r["caption"], style=r["style"],
                       source=r["source"])
        if op in ("index", "index_clips"):
            r = index_clips(clips)
            _audit("index", f"count={r['count']}")
            return _ok("index", **r)
        if op in ("search", "find"):
            r = search(query, top_k)
            _audit("search", f"hits={len(r['results'])}")
            return _ok("search", **r)
        if op in ("summarize", "summary"):
            r = summarize(clips if clips is not None else tags, sentences)
            _audit("summarize", f"sentences={r['count']}")
            return _ok("summarize", **r)
        if op in ("visual_qa", "qa", "ask"):
            r = visual_qa(question or query, top_k=top_k)
            _audit("visual_qa", f"source={r['source']}")
            return _ok("visual_qa", **r)
        if op == "batch":
            r = batch(clips if clips is not None else tags, batch_op)
            _audit("batch", f"op={batch_op} count={r['count']}")
            return _ok("batch", count=r["count"], results=r["results"])
        if op in ("events", "audit"):
            return events(event_limit)
        if op == "stats":
            return stats()
        if op == "clean":
            return clean(confirm)
        return _err(op, f"unknown op: {op}")
    except Exception as exc:
        return _err(op, f"{type(exc).__name__}: {exc}")


def handle_video_vl_command(text: str, user_input: str = "") -> str:
    parts = str(text or "").split()
    op = parts[1] if len(parts) > 1 else "check"
    kv: dict[str, str] = {}
    for item in parts[2:]:
        if "=" in item:
            k, v = item.split("=", 1)
            kv[k.strip().lower()] = v.strip()
    kwargs: dict[str, Any] = {k: v for k, v in kv.items() if k in (
        "tags", "clips", "query", "question", "duration", "fps", "limit",
        "top_k", "style", "sentences", "batch_op", "event_limit")}
    for key, cast in (("duration", float), ("fps", float), ("limit", int),
                      ("top_k", int), ("sentences", int), ("event_limit", int)):
        if key in kwargs:
            try:
                kwargs[key] = cast(kwargs[key])
            except ValueError:
                return _redact(f"invalid value for {key}")
    return json.dumps(tool_video_vl(op=op, **kwargs), ensure_ascii=False)


__all__ = [
    "tool_video_vl", "handle_video_vl_command", "sample_frames", "caption",
    "index_clips", "search", "summarize", "visual_qa", "batch", "events",
    "stats", "clean", "VERSION",
]
VERSION = _VERSION
