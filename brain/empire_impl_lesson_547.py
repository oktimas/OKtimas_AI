"""Native ops for the two domains added by Hassan's fourth repo list.

* `catalog-registry`  — the awesome-list / public-API catalog family (#14-#29)
* `3d-reconstruction` — NeRF / Gaussian-splatting / image-to-3D family (#97-#134)

Pure standard library, deterministic, no network, no upstream code.
"""
from __future__ import annotations

import math
import re
from typing import Any, Dict, Iterable, List, Optional

_WORD = re.compile(r"[a-z0-9]+")


def _tokens(text: Any) -> set:
    return {w for w in _WORD.findall(str(text or "").lower()) if len(w) > 1}


def _as_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        return list(value)
    return [value]


# --------------------------------------------------------------------------- #
# catalog-registry
# --------------------------------------------------------------------------- #
def catalog_search(entries: Optional[Iterable[Any]] = None, query: str = "",
                   k: int = 5, tags: Optional[Iterable[str]] = None) -> Dict[str, Any]:
    """Rank catalog entries (name/description/url/tags) against a query.

    Deterministic token overlap with a small exact-phrase bonus, so the same
    catalog + query always yields the same ranking.
    """
    rows = [e for e in _as_list(entries) if isinstance(e, dict)]
    if not rows:
        return {"query": query, "matches": 0, "results": [],
                "note": "pass entries=[{name, description, url, tags}]"}
    want_tags = {str(t).lower() for t in _as_list(tags) if str(t).strip()}
    q = str(query or "").strip().lower()
    q_tokens = _tokens(q)
    scored = []
    for entry in rows:
        entry_tags = {str(t).lower() for t in _as_list(entry.get("tags"))}
        if want_tags and not (want_tags & entry_tags):
            continue
        text = " ".join([
            str(entry.get("name", "")), str(entry.get("description", "")),
            str(entry.get("url", "")), str(entry.get("category", "")),
            " ".join(sorted(entry_tags)),
        ])
        doc = _tokens(text)
        if q_tokens:
            score = len(q_tokens & doc) / max(1, len(q_tokens))
        else:
            score = 0.0
        if q and q in text.lower():
            score += 0.25
        scored.append((round(score, 4), entry))
    scored.sort(key=lambda pair: (-pair[0], str(pair[1].get("name", "")).lower()))
    limit = max(1, min(int(k or 5), 50))
    results = [{
        "name": str(e.get("name") or e.get("url") or ""), "url": str(e.get("url", "")),
        "category": str(e.get("category", "")), "license": str(e.get("license", "")),
        "score": s,
    } for s, e in scored[:limit]]
    return {"query": query, "searched": len(rows), "matches": len(scored),
            "results": results}


def catalog_entry(name: str = "", description: str = "", url: str = "",
                  license: str = "", tags: Optional[Iterable[str]] = None,
                  category: str = "") -> Dict[str, Any]:
    """Validate and normalise one catalog card (awesome-list style row)."""
    warnings: List[str] = []
    clean = str(name or "").strip()
    if not clean:
        warnings.append("name is required")
    link = str(url or "").strip()
    if not link:
        warnings.append("url is required")
    elif not link.lower().startswith(("http://", "https://")):
        warnings.append("url must start with http:// or https://")
    elif link.lower().startswith("http://"):
        warnings.append("http:// is insecure — prefer https://")
    tag_list: List[str] = []
    for tag in _as_list(tags):
        t = str(tag).strip().lower()
        if t and t not in tag_list:
            tag_list.append(t)
    if len(tag_list) > 12:
        warnings.append("more than 12 tags — trim for searchability")
        tag_list = tag_list[:12]
    slug = re.sub(r"[^a-z0-9]+", "-", clean.lower()).strip("-")
    card = {
        "name": clean, "slug": slug or "entry", "url": link,
        "description": str(description or "").strip(),
        "license": str(license or "unverified").strip() or "unverified",
        "tags": tag_list, "category": str(category or "").strip(),
    }
    return {"ok": not any(w in ("name is required", "url is required") for w in warnings),
            "entry": card, "warnings": warnings}


def catalog_audit(entries: Optional[Iterable[Any]] = None,
                  required: Optional[Iterable[str]] = None) -> Dict[str, Any]:
    """Audit a catalog for duplicates, missing fields, insecure links and thin rows."""
    rows = [e for e in _as_list(entries) if isinstance(e, dict)]
    need = [str(f) for f in _as_list(required)] or ["name", "url"]
    seen_names: Dict[str, int] = {}
    seen_urls: Dict[str, int] = {}
    missing: List[Dict[str, str]] = []
    insecure: List[str] = []
    issues = 0
    for index, entry in enumerate(rows):
        label = str(entry.get("name") or entry.get("url") or "#%d" % index)
        for field in need:
            if not str(entry.get(field, "")).strip():
                missing.append({"entry": label, "field": field})
                issues += 1
        name_key = str(entry.get("name", "")).strip().lower()
        url_key = str(entry.get("url", "")).strip().lower().rstrip("/")
        if name_key:
            seen_names[name_key] = seen_names.get(name_key, 0) + 1
        if url_key:
            seen_urls[url_key] = seen_urls.get(url_key, 0) + 1
        if url_key.startswith("http://"):
            insecure.append(label)
    dup_names = sorted(n for n, c in seen_names.items() if c > 1)
    dup_urls = sorted(u for u, c in seen_urls.items() if c > 1)
    issues += len(dup_names) + len(dup_urls) + len(insecure)
    total = len(rows)
    return {"entries": total, "duplicate_names": dup_names[:20],
            "duplicate_urls": dup_urls[:20], "missing_fields": missing[:20],
            "insecure_urls": insecure[:20], "issues": issues,
            "clean_ratio": round(max(0.0, 1 - issues / max(1, total)), 4)}


# --------------------------------------------------------------------------- #
# 3d-reconstruction
# --------------------------------------------------------------------------- #
_METHODS: Dict[str, Dict[str, Any]] = {
    "gaussian_splatting": {"minutes_per_image": 1.2, "gpu_mb": 6144, "output": "splat + optional mesh"},
    "nerf": {"minutes_per_image": 3.5, "gpu_mb": 8192, "output": "density field + mesh export"},
    "image_to_mesh": {"minutes_per_image": 0.4, "gpu_mb": 4096, "output": "textured mesh"},
    "photogrammetry": {"minutes_per_image": 2.0, "gpu_mb": 2048, "output": "dense mesh + texture"},
}
_QUALITY = {"draft": 0.5, "balanced": 1.0, "high": 2.2, "ultra": 4.0}


def scene_plan(images: int = 24, method: str = "gaussian_splatting",
               quality: str = "balanced", gpu_mb: int = 8192) -> Dict[str, Any]:
    """Plan a reconstruction run: steps, time and GPU-memory estimate."""
    count = max(1, int(images or 1))
    key = str(method or "gaussian_splatting").strip().lower()
    if key not in _METHODS:
        return {"ok": False, "error": "unknown method", "methods": sorted(_METHODS)}
    q = str(quality or "balanced").strip().lower()
    factor = _QUALITY.get(q)
    if factor is None:
        return {"ok": False, "error": "unknown quality", "qualities": sorted(_QUALITY)}
    spec = _METHODS[key]
    minutes = round(count * spec["minutes_per_image"] * factor, 1)
    need = int(spec["gpu_mb"] * min(2.0, max(0.75, factor)))
    steps = [
        "validate %d input views (overlap, sharpness, EXIF)" % count,
        "estimate camera poses (COLMAP or learned pose head)",
        "train the %s representation at %s quality" % (key, q),
        "export %s" % spec["output"],
        "render held-out views and report PSNR/SSIM before shipping",
    ]
    warnings: List[str] = []
    if count < 12:
        warnings.append("fewer than 12 views — weak coverage for full 360 scenes")
    if need > int(gpu_mb or 0):
        warnings.append("estimated %d MB > available %d MB; use draft or tile the scene"
                        % (need, int(gpu_mb or 0)))
    return {"ok": True, "method": key, "quality": q, "images": count,
            "estimated_minutes": minutes, "gpu_memory_mb": need,
            "output": spec["output"], "steps": steps, "warnings": warnings}


def splat_budget(gaussians: int = 1000000, bytes_per_gaussian: int = 236,
                 budget_mb: int = 8192, target_fps: int = 60) -> Dict[str, Any]:
    """Memory/throughput budget for a Gaussian-splat scene."""
    count = max(1, int(gaussians or 1))
    per = max(8, int(bytes_per_gaussian or 236))
    budget = max(1, int(budget_mb or 1))
    memory_mb = count * per / (1024 * 1024)
    max_count = int(budget * 1024 * 1024 / per)
    fps = round(min(240.0, 140.0 * math.sqrt(1000000.0 / count)), 1)
    advice: List[str] = []
    if memory_mb > budget * 0.85:
        advice.append("over 85%% of budget — prune splats or quantise attributes")
    if count > 3000000:
        advice.append("above 3M splats: sort by importance and stream level-of-detail")
    if fps < target_fps:
        advice.append("estimated %.1f fps < target %d — reduce splats or resolution" % (fps, target_fps))
    if not advice:
        advice.append("within budget at the target frame rate")
    return {"gaussians": count, "bytes_per_gaussian": per,
            "memory_mb": round(memory_mb, 1), "budget_mb": budget,
            "headroom_mb": round(budget - memory_mb, 1),
            "max_gaussians_for_budget": max_count,
            "estimated_fps": fps, "target_fps": int(target_fps), "advice": advice}


def camera_plan(views: int = 36, radius: float = 2.0, height: float = 0.0,
                mode: str = "orbit", fov_deg: float = 50.0) -> Dict[str, Any]:
    """Camera ring for capturing/replaying a scene; reports coverage and gaps."""
    count = max(3, int(views or 3))
    r = max(0.1, float(radius or 0.1))
    h = float(height or 0.0)
    fov = max(5.0, min(170.0, float(fov_deg or 50.0)))
    step = 360.0 / count
    positions = []
    for i in range(min(count, 12)):
        angle = math.radians(step * i)
        positions.append({"index": i, "angle_deg": round(step * i, 1),
                          "x": round(r * math.cos(angle), 3),
                          "y": round(h, 3),
                          "z": round(r * math.sin(angle), 3)})
    overlap = round(max(0.0, min(1.0, fov / step)), 3)
    warnings: List[str] = []
    if step > fov:
        warnings.append("angular step %.1f° > FOV %.1f° — coverage gaps between views" % (step, fov))
    if count < 12:
        warnings.append("fewer than 12 views — add views for smoother interpolation")
    arc = 2 * math.pi * r
    return {"mode": str(mode or "orbit"), "views": count, "fov_deg": fov,
            "step_deg": round(step, 2), "angular_overlap": overlap,
            "path_length": round(arc, 3), "positions": positions,
            "warnings": warnings}


__all__ = ["catalog_search", "catalog_entry", "catalog_audit",
           "scene_plan", "splat_budget", "camera_plan"]
