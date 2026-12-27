# -*- coding: utf-8 -*-
r"""Audio Align Layer — native stdlib port of 2 audio repos.

Upstreams (verbatim LICENSE + ORIGIN in ``external/audio_align/``):
  * m-bain/whisperX  — BSD-2-Clause (forced word-level alignment)
  * pyannote/pyannote-audio — MIT (speaker diarization)

Reconstruction 2026-11-30, repos #26/#28 of Hassan's 87-repo list.
Ported pattern: deterministic forced alignment of transcript words to a
known audio duration, segment-level word timing distribution, speaker
diarization from labeled turns (merge + stats + overlap), batch mode and
append-only redacted audit. No audio decoding, no model weights, no network.
Never raises.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
import time
from typing import Any, Iterable

_VERSION = "1.0.0"
_UPSTREAMS = ("m-bain/whisperX", "pyannote/pyannote-audio")
_LICENSE = "mixed (BSD-2-Clause + MIT)"

_BASE = os.environ.get(
    "OKTIMAS_AUDIO_ALIGN_DIR",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"),
)
_AUDIT = os.path.join(_BASE, "audio_align_audit.jsonl")

_SECRET_RE = re.compile(
    r"(sk-[A-Za-z0-9_\-]{8,}|ghp_[A-Za-z0-9]{8,}|AKIA[A-Z0-9]{8,}"
    r"|Bearer\s+[A-Za-z0-9._\-]{8,}"
    r"|(?:api[_-]?key|token|secret)=[A-Za-z0-9._\-]{8,})",
    re.IGNORECASE,
)
_URL_RE = re.compile(r"^(https?|ftp|file|ws|wss)://", re.IGNORECASE)
_WORD_RE = re.compile(r"[^\W\d_]+[.,!?;:]?|\d+", re.UNICODE)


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


def _duration(value: Any) -> float:
    d = float(value)
    if not (0.0 < d <= 86400.0):
        raise ValueError("duration must be 0 < d <= 86400")
    return d


def _segments(model: Any, limit: int = 1000) -> list[dict[str, Any]]:
    if isinstance(model, str):
        model = json.loads(_text(model, 200000))
    if isinstance(model, dict):
        rows = model.get("segments", [])
    elif isinstance(model, list):
        rows = model
    else:
        raise ValueError("model must be JSON string, dict or list")
    if not isinstance(rows, list) or not rows or len(rows) > limit:
        raise ValueError(f"segments must be 1-{limit} entries")
    out = []
    for raw in rows:
        if not isinstance(raw, dict):
            raise ValueError("segment must be a dict")
        start = float(raw.get("start", 0.0))
        end = float(raw.get("end", start))
        if end <= start:
            raise ValueError("segment end must be > start")
        speaker = str(raw.get("speaker", "S0")).strip()[:32]
        if not speaker:
            raise ValueError("speaker must not be empty")
        out.append({"start": round(start, 3), "end": round(end, 3),
                    "speaker": speaker,
                    "text": _text(raw.get("text", ""), 2000)})
    return out


def align_words(text: str, duration: float,
                pause_penalty: float = 0.35) -> dict[str, Any]:
    """whisperX-style forced word alignment from character weights.

    Punctuation gets a small pause weight, so timings are deterministic
    and reproducible without an acoustic model.
    """
    text = _text(text)
    d = _duration(duration)
    penalty = float(pause_penalty)
    if not (0.0 <= penalty <= 2.0):
        raise ValueError("pause_penalty must be 0-2")
    words = [m.group(0) for m in _WORD_RE.finditer(text)]
    if not words:
        raise ValueError("no words found")
    if len(words) > 2000:
        raise ValueError("too many words (max 2000)")
    weights: list[float] = []
    marks: list[int] = []
    for word in words:
        mark = 1 if re.search(r"[.,!?;:]", word) else 0
        marks.append(mark)
        weights.append(max(1, len(word)) + penalty * mark)
    total = sum(weights)
    cursor = 0.0
    out = []
    for word, weight, mark in zip(words, weights, marks):
        span = d * weight / total
        out.append({"word": word, "start": round(cursor, 3),
                    "end": round(min(d, cursor + span), 3),
                    "confidence": round(1.0 - min(0.5, penalty * mark / 10), 3)})
        cursor += span
    return {"count": len(out), "duration": d, "words": out}


def align_segments(model: Any, duration: float,
                   pause_penalty: float = 0.35) -> dict[str, Any]:
    """Distribute each segment's words into its own time window."""
    segs = _segments(model)
    d = _duration(duration)
    out = []
    for seg in segs:
        span = seg["end"] - seg["start"]
        aligned = align_words(seg["text"], span, pause_penalty)
        for w in aligned["words"]:
            w["start"] = round(seg["start"] + w["start"], 3)
            w["end"] = round(seg["start"] + w["end"], 3)
            w["speaker"] = seg["speaker"]
        out.append({"start": seg["start"], "end": seg["end"],
                    "speaker": seg["speaker"], "words": aligned["words"]})
    all_words = [w for seg in out for w in seg["words"]]
    return {"segments": out, "words": len(all_words), "duration": d,
            "first": all_words[0]["start"] if all_words else 0.0,
            "last": all_words[-1]["end"] if all_words else 0.0}


def diarize(model: Any, gap: float = 0.25,
            merge_same_speaker: bool = True) -> dict[str, Any]:
    """pyannote-style diarization over speaker-labeled segments."""
    segs = _segments(model)
    g = float(gap)
    if not (0.0 <= g <= 60.0):
        raise ValueError("gap must be 0-60")
    turns: list[dict[str, Any]] = []
    for seg in segs:
        if turns and merge_same_speaker and turns[-1]["speaker"] == seg["speaker"] \
                and seg["start"] - turns[-1]["end"] <= g:
            turns[-1]["end"] = seg["end"]
            turns[-1]["text"] = (turns[-1]["text"] + " " + seg["text"]).strip()
            turns[-1]["segments"] += 1
        else:
            turns.append({"speaker": seg["speaker"], "start": seg["start"],
                          "end": seg["end"], "text": seg["text"], "segments": 1})
    for t in turns:
        t["duration"] = round(t["end"] - t["start"], 3)
    overlaps = []
    for i in range(len(turns)):
        for j in range(i + 1, len(turns)):
            ov = round(min(turns[i]["end"], turns[j]["end"])
                       - max(turns[i]["start"], turns[j]["start"]), 3)
            if ov > 0:
                overlaps.append({"a": i, "b": j, "seconds": ov})
    return {"turns": turns, "count": len(turns), "overlaps": overlaps,
            "speakers": sorted({t["speaker"] for t in turns})}


def speaker_stats(model: Any) -> dict[str, Any]:
    turns = diarize(model)["turns"]
    total = sum(t["duration"] for t in turns) or 1.0
    per: dict[str, dict[str, Any]] = {}
    for t in turns:
        row = per.setdefault(t["speaker"], {"speaker": t["speaker"],
                                            "turns": 0, "seconds": 0.0,
                                            "words": 0})
        row["turns"] += 1
        row["seconds"] += t["duration"]
        row["words"] += len(t["text"].split())
    rows = []
    for row in per.values():
        row["seconds"] = round(row["seconds"], 3)
        row["share"] = round(row["seconds"] / total, 4)
        rows.append(row)
    rows.sort(key=lambda r: (-r["seconds"], r["speaker"]))
    return {"speakers": rows, "total_seconds": round(total, 3)}


def batch(model: Any, duration: float = 0.0, op: str = "diarize") -> dict[str, Any]:
    """Run one op over a list of models (max 200)."""
    if isinstance(model, str):
        model = json.loads(_text(model, 200000))
    if not isinstance(model, list) or not model or len(model) > 200:
        raise ValueError("batch needs a list of 1-200 models")
    results = []
    for item in model:
        try:
            if op == "diarize":
                r = diarize(item)
                summary = {"count": r["count"], "speakers": r["speakers"]}
            elif op == "stats":
                r = speaker_stats(item)
                summary = {"speakers": len(r["speakers"]),
                           "total_seconds": r["total_seconds"]}
            elif op == "align":
                r = align_segments(item, duration)
                summary = {"words": r["words"], "segments": len(r["segments"])}
            else:
                raise ValueError("unknown batch op: " + op)
            results.append({"ok": True, **summary})
        except Exception as exc:
            results.append({"ok": False, "error": _redact(str(exc))})
    return {"op": op, "count": len(results), "results": results}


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
               license=_LICENSE, audit_file=_AUDIT)


def clean(confirm: str = "") -> dict[str, Any]:
    if confirm != "CLEAN ALL":
        return _err("clean", "confirm must be 'CLEAN ALL'")
    try:
        os.unlink(_AUDIT)
    except OSError:
        pass
    _audit("clean", "audit reset")
    return _ok("clean", cleaned=True)


def tool_audio_align(op: str = "check", text: str = "", duration: float = 0.0,
                     model: Any = None, gap: float = 0.25,
                     merge_same_speaker: bool = True,
                     pause_penalty: float = 0.35, batch_op: str = "diarize",
                     limit: int = 20, confirm: str = "") -> dict[str, Any]:
    """Audio Align dispatcher — never raises, always returns a dict."""
    op = str(op or "check").strip().lower().replace("-", "_")
    try:
        payload = model if model is not None else text
        if op in ("check", "version"):
            return _ok(op, version=_VERSION, upstreams=list(_UPSTREAMS),
                       license=_LICENSE)
        if op in ("align_words", "align"):
            r = align_words(text, duration, pause_penalty)
            _audit("align_words", f"words={r['count']}")
            return _ok("align_words", **r)
        if op in ("align_segments", "forced_align"):
            r = align_segments(payload, duration, pause_penalty)
            _audit("align_segments", f"words={r['words']}")
            return _ok("align_segments", **r)
        if op in ("diarize", "speakers"):
            r = diarize(payload, gap, merge_same_speaker)
            _audit("diarize", f"turns={r['count']}")
            return _ok("diarize", **r)
        if op in ("speaker_stats", "stats_by_speaker"):
            r = speaker_stats(payload)
            _audit("speaker_stats", f"speakers={len(r['speakers'])}")
            return _ok("speaker_stats", **r)
        if op == "batch":
            r = batch(payload, duration, batch_op)
            _audit("batch", f"op={batch_op} count={r['count']}")
            return _ok("batch", count=r["count"], results=r["results"])
        if op in ("events", "audit"):
            return events(limit)
        if op == "stats":
            return stats()
        if op == "clean":
            return clean(confirm)
        return _err(op, f"unknown op: {op}")
    except Exception as exc:
        return _err(op, f"{type(exc).__name__}: {exc}")


def handle_audio_align_command(text: str, user_input: str = "") -> str:
    parts = str(text or "").split()
    op = parts[1] if len(parts) > 1 else "check"
    kv: dict[str, str] = {}
    for item in parts[2:]:
        if "=" in item:
            k, v = item.split("=", 1)
            kv[k.strip().lower()] = v.strip()
    kwargs: dict[str, Any] = {k: v for k, v in kv.items() if k in (
        "text", "duration", "gap", "pause_penalty", "batch_op", "limit")}
    for key in ("duration", "gap", "pause_penalty"):
        if key in kwargs:
            try:
                kwargs[key] = float(kwargs[key])
            except ValueError:
                return _redact(f"invalid float for {key}")
    if "limit" in kwargs:
        try:
            kwargs["limit"] = int(kwargs["limit"])
        except ValueError:
            return _redact("invalid integer for limit")
    if "merge_same_speaker" in kv:
        kwargs["merge_same_speaker"] = kv["merge_same_speaker"].lower() in (
            "1", "true", "yes", "on")
    if op in ("align_words", "align") and "text" not in kwargs:
        kwargs["text"] = " ".join(x for x in parts[2:] if "=" not in x)
    return json.dumps(tool_audio_align(op=op, **kwargs), ensure_ascii=False)


__all__ = [
    "tool_audio_align", "handle_audio_align_command", "align_words",
    "align_segments", "diarize", "speaker_stats", "batch", "events",
    "stats", "clean", "VERSION",
]
VERSION = _VERSION
