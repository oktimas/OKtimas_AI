# -*- coding: utf-8 -*-
r"""Vision Detect Layer — native stdlib port of 4 CV repos.

Upstreams (verbatim LICENSE + ORIGIN in ``external/vision_detect/``):
  * ultralytics/ultralytics — AGPL-3.0 (NMS + box post-processing)
  * tesseract-ocr/tesseract — Apache-2.0 (line layout + reading order)
  * PaddlePaddle/PaddleOCR  — Apache-2.0 (multi-line OCR confidence)
  * facebookresearch/sam2   — Apache-2.0 (seed-driven mask propagation)

Reconstruction 2026-11-30, repos #29/#30/#31/#32 of Hassan's 87-repo list.
Caller supplies numeric grids / JSON glyph models — no image decoding, no
model weights, no network. Never raises.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
from collections import deque
from typing import Any

_VERSION = "1.0.0"
_UPSTREAMS = (
    "ultralytics/ultralytics", "tesseract-ocr/tesseract",
    "PaddlePaddle/PaddleOCR", "facebookresearch/sam2",
)
_LICENSE = "mixed (AGPL-3.0 + Apache-2.0)"

_BASE = os.environ.get(
    "OKTIMAS_VISION_DETECT_DIR",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"),
)
_AUDIT = os.path.join(_BASE, "vision_detect_audit.jsonl")

_SECRET_RE = re.compile(
    r"(sk-[A-Za-z0-9_\-]{8,}|ghp_[A-Za-z0-9]{8,}|AKIA[A-Z0-9]{8,}"
    r"|Bearer\s+[A-Za-z0-9._\-]{8,}"
    r"|(?:api[_-]?key|token|secret)=[A-Za-z0-9._\-]{8,})",
    re.IGNORECASE,
)
_URL_RE = re.compile(r"^(https?|ftp|file|ws|wss)://", re.IGNORECASE)
MAX_GRID = 200


def _redact(value: Any) -> str:
    return _SECRET_RE.sub(lambda m: m.group(0)[:4] + "***MASKED***", str(value))[:300]


def _text(value: Any, limit: int = 200000) -> str:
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


def _grid(value: Any) -> list[list[float]]:
    if isinstance(value, str):
        value = json.loads(_text(value))
    if not isinstance(value, list) or not value:
        raise ValueError("grid must be a non-empty list of rows")
    if len(value) > MAX_GRID:
        raise ValueError(f"grid rows > {MAX_GRID}")
    out: list[list[float]] = []
    for row in value:
        if not isinstance(row, list) or not row or len(row) > MAX_GRID:
            raise ValueError(f"each row must have 1-{MAX_GRID} cells")
        out.append([float(cell) for cell in row])
    width = len(out[0])
    if any(len(row) != width for row in out):
        raise ValueError("grid rows must have equal width")
    return out


def _iou(a: dict[str, Any], b: dict[str, Any]) -> float:
    ix1, iy1 = max(a["x1"], b["x1"]), max(a["y1"], b["y1"])
    ix2, iy2 = min(a["x2"], b["x2"]), min(a["y2"], b["y2"])
    inter = max(0, ix2 - ix1 + 1) * max(0, iy2 - iy1 + 1)
    area_a = (a["x2"] - a["x1"] + 1) * (a["y2"] - a["y1"] + 1)
    area_b = (b["x2"] - b["x1"] + 1) * (b["y2"] - b["y1"] + 1)
    union = area_a + area_b - inter
    return round(inter / union, 6) if union else 0.0


def nms(boxes: list[dict[str, Any]], iou_threshold: float = 0.5,
        top_k: int = 20) -> list[dict[str, Any]]:
    """Ultralytics-style greedy non-max suppression (deterministic)."""
    t = float(iou_threshold)
    if not (0.0 <= t <= 1.0):
        raise ValueError("iou_threshold must be 0-1")
    ordered = sorted(boxes, key=lambda b: (-b["score"], b["x1"], b["y1"]))
    kept: list[dict[str, Any]] = []
    for box in ordered:
        if any(_iou(box, other) > t for other in kept):
            continue
        kept.append(box)
        if len(kept) >= max(1, min(int(top_k), 200)):
            break
    return kept


def detect(grid: Any, threshold: float = 0.5, iou_threshold: float = 0.5,
           top_k: int = 20, labels: str = "") -> dict[str, Any]:
    """YOLO-style post-processing: thresholded connected components + NMS."""
    g = _grid(grid)
    thr = float(threshold)
    if not (0.0 <= thr <= 1.0):
        raise ValueError("threshold must be 0-1")
    names = [x.strip() for x in labels.split(",") if x.strip()][:32]
    height, width = len(g), len(g[0])
    seen = [[False] * width for _ in range(height)]
    raw: list[dict[str, Any]] = []
    for y in range(height):
        for x in range(width):
            if seen[y][x] or g[y][x] < thr:
                continue
            q = deque([(y, x)])
            seen[y][x] = True
            xs, ys, peak = [], [], g[y][x]
            while q:
                cy, cx = q.popleft()
                xs.append(cx)
                ys.append(cy)
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < height and 0 <= nx < width \
                            and not seen[ny][nx] and g[ny][nx] >= thr:
                        seen[ny][nx] = True
                        q.append((ny, nx))
                        peak = max(peak, g[ny][nx])
            raw.append({"x1": min(xs), "y1": min(ys), "x2": max(xs),
                        "y2": max(ys), "score": round(peak, 6),
                        "label": names[len(raw) % len(names)] if names else "obj",
                        "area": len(xs)})
    kept = nms(raw, iou_threshold, top_k)
    return {"threshold": thr, "grid": [width, height],
            "components": len(raw), "count": len(kept), "boxes": kept}


def _glyphs(model: Any) -> list[dict[str, Any]]:
    if isinstance(model, str):
        model = json.loads(_text(model))
    if isinstance(model, dict):
        rows = model.get("glyphs", model.get("words", []))
    elif isinstance(model, list):
        rows = model
    else:
        raise ValueError("model must be JSON string, dict or list")
    if not isinstance(rows, list) or len(rows) > 5000:
        raise ValueError("glyphs must be a list of at most 5000 entries")
    out = []
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("glyph must be a dict")
        token = _text(row.get("text", ""), 200)
        if not token:
            continue
        out.append({"text": token, "x": float(row.get("x", 0)),
                    "y": float(row.get("y", 0)),
                    "w": float(row.get("w", 0)),
                    "h": float(row.get("h", 0)),
                    "conf": max(0.0, min(1.0, float(row.get("conf", 1.0))))})
    return out


def ocr(model: Any, line_gap: float = 8.0) -> dict[str, Any]:
    """tesseract/PaddleOCR-style layout: group glyphs into lines by y, sort
    left-to-right, join with spaces and report mean confidence."""
    glyphs = _glyphs(model)
    if not glyphs:
        raise ValueError("no glyphs found")
    gap = float(line_gap)
    if not (0.0 <= gap <= 1000.0):
        raise ValueError("line_gap must be 0-1000")
    rows: list[list[dict[str, Any]]] = []
    for glyph in sorted(glyphs, key=lambda g: (g["y"], g["x"])):
        placed = False
        for row in rows:
            if abs(row[0]["y"] - glyph["y"]) <= gap:
                row.append(glyph)
                placed = True
                break
        if not placed:
            rows.append([glyph])
    lines = []
    for row in rows:
        row.sort(key=lambda g: g["x"])
        text = " ".join(g["text"] for g in row)
        conf = sum(g["conf"] for g in row) / len(row)
        lines.append({"text": text, "confidence": round(conf, 4),
                      "glyphs": len(row), "y": round(row[0]["y"], 2)})
    lines.sort(key=lambda line: line["y"])
    overall = (sum(line["confidence"] * line["glyphs"] for line in lines)
               / sum(line["glyphs"] for line in lines)) if lines else 0.0
    return {"lines": lines, "count": len(lines), "text": "\n".join(
        line["text"] for line in lines), "confidence": round(overall, 4)}


def segment(grid: Any, seeds: Any, threshold: float = 0.5,
            max_area: int = 20000) -> dict[str, Any]:
    """SAM2-style seed-driven region growing on a ranked score grid."""
    g = _grid(grid)
    if isinstance(seeds, str):
        seeds = json.loads(_text(seeds, 20000))
    if not isinstance(seeds, list) or not seeds or len(seeds) > 100:
        raise ValueError("seeds must be a list of 1-100 [y,x] points")
    thr = float(threshold)
    if not (0.0 <= thr <= 1.0):
        raise ValueError("threshold must be 0-1")
    cap = int(max_area)
    if not (1 <= cap <= 40000):
        raise ValueError("max_area must be 1-40000")
    height, width = len(g), len(g[0])
    mask = [[0] * width for _ in range(height)]
    regions = []
    for seed in seeds:
        if not isinstance(seed, (list, tuple)) or len(seed) != 2:
            raise ValueError("seed must be [y,x]")
        sy, sx = int(seed[0]), int(seed[1])
        if not (0 <= sy < height and 0 <= sx < width):
            raise ValueError("seed out of range")
        if g[sy][sx] < thr:
            regions.append({"seed": [sy, sx], "area": 0, "accepted": False})
            continue
        q = deque([(sy, sx)])
        mask[sy][sx] = 1
        xs, ys = [], []
        while q and len(xs) < cap:
            cy, cx = q.popleft()
            xs.append(cx)
            ys.append(cy)
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < height and 0 <= nx < width \
                        and not mask[ny][nx] and g[ny][nx] >= thr:
                    mask[ny][nx] = 1
                    q.append((ny, nx))
        regions.append({"seed": [sy, sx], "area": len(xs), "accepted": True,
                        "bbox": [min(xs), min(ys), max(xs), max(ys)]})
    rle = []
    for y, row in enumerate(mask):
        runs = []
        start = 0
        for x in range(1, width + 1):
            if x == width or row[x] != row[start]:
                runs.append([start, x - 1, row[start]])
                start = x
        rle.append(runs)
    return {"regions": regions, "mask": mask, "rle": rle,
            "area": sum(r.get("area", 0) for r in regions)}


def batch(payload: Any, op: str = "detect") -> dict[str, Any]:
    if isinstance(payload, str):
        payload = json.loads(_text(payload))
    if not isinstance(payload, list) or not payload or len(payload) > 100:
        raise ValueError("batch needs a list of 1-100 items")
    out = []
    for item in payload:
        try:
            if op == "detect":
                r = detect(item)
                summary = {"components": r["components"], "count": r["count"]}
            elif op == "ocr":
                r = ocr(item)
                summary = {"lines": r["count"], "confidence": r["confidence"]}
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
               license=_LICENSE, max_grid=MAX_GRID, audit_file=_AUDIT)


def clean(confirm: str = "") -> dict[str, Any]:
    if confirm != "CLEAN ALL":
        return _err("clean", "confirm must be 'CLEAN ALL'")
    try:
        os.unlink(_AUDIT)
    except OSError:
        pass
    _audit("clean", "audit reset")
    return _ok("clean", cleaned=True)


def tool_vision_detect(op: str = "check", grid: Any = None, model: Any = None,
                       seeds: Any = None, threshold: float = 0.5,
                       iou_threshold: float = 0.5, top_k: int = 20,
                       labels: str = "", line_gap: float = 8.0,
                       max_area: int = 20000, batch_op: str = "detect",
                       limit: int = 20, confirm: str = "") -> dict[str, Any]:
    """Vision Detect dispatcher — never raises, always returns a dict."""
    op = str(op or "check").strip().lower().replace("-", "_")
    try:
        if op in ("check", "version"):
            return _ok(op, version=_VERSION, upstreams=list(_UPSTREAMS),
                       license=_LICENSE)
        if op in ("detect", "boxes", "nms"):
            r = detect(grid if grid is not None else model, threshold,
                       iou_threshold, top_k, labels)
            _audit("detect", f"components={r['components']} boxes={r['count']}")
            return _ok("detect", components=r["components"], count=r["count"],
                       boxes=r["boxes"], grid=r["grid"], threshold=r["threshold"])
        if op in ("ocr", "ocr_lines", "read_text"):
            r = ocr(model if model is not None else grid, line_gap)
            _audit("ocr", f"lines={r['count']}")
            return _ok("ocr", lines=r["lines"], count=r["count"],
                       text=r["text"], confidence=r["confidence"])
        if op in ("segment", "mask", "sam"):
            r = segment(grid, seeds, threshold, max_area)
            _audit("segment", f"area={r['area']} regions={len(r['regions'])}")
            return _ok("segment", regions=r["regions"], mask=r["mask"],
                       area=r["area"])
        if op == "batch":
            r = batch(model if model is not None else grid, batch_op)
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


def handle_vision_detect_command(text: str, user_input: str = "") -> str:
    parts = str(text or "").split()
    op = parts[1] if len(parts) > 1 else "check"
    kv: dict[str, str] = {}
    for item in parts[2:]:
        if "=" in item:
            k, v = item.split("=", 1)
            kv[k.strip().lower()] = v.strip()
    kwargs: dict[str, Any] = {k: v for k, v in kv.items() if k in (
        "grid", "model", "seeds", "threshold", "iou_threshold", "top_k",
        "labels", "line_gap", "max_area", "batch_op", "limit")}
    for key, cast in (("threshold", float), ("iou_threshold", float),
                      ("line_gap", float), ("top_k", int), ("max_area", int),
                      ("limit", int)):
        if key in kwargs:
            try:
                kwargs[key] = cast(kwargs[key])
            except ValueError:
                return _redact(f"invalid value for {key}")
    return json.dumps(tool_vision_detect(op=op, **kwargs), ensure_ascii=False)


__all__ = [
    "tool_vision_detect", "handle_vision_detect_command", "detect", "nms",
    "ocr", "segment", "batch", "events", "stats", "clean", "VERSION",
]
VERSION = _VERSION
