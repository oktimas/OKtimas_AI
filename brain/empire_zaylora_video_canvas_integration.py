"""Video Canvas integration for OKTIMAS (3846/550) — peft-quantization.

Upstream : https://github.com/zaylora/video-canvas
License  : MIT
Tier     : native-offline
Ops      : demo | lora_plan | quant_plan | config_review

What OKTIMAS does with it: Kule: Turn your ideas into videos. An open-source AI creative studio for stories, visuals, and sound. 连镜：把灵感变成视频。开源 AI 创作工作台，让故事、画面和声音一起成形。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3846, 'slug': 'zaylora/video-canvas', 'name': 'Video Canvas', 'license': 'MIT', 'domain': 'peft-quantization', 'summary': 'Kule: Turn your ideas into videos. An open-source AI creative studio for stories, visuals, and sound. 连镜：把灵感变成视频。开源 AI 创作工作台，让故事、画面和声音一起成形。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": "https://github.com/" + SLUG,
    "license": SPEC["license"],
    "domain": SPEC["domain"],
    "tier": "native-offline",
    "offline": True,
    "available": True,
    "ops": _er.ops_of(SPEC),
    "summary": SPEC["summary"],
    "memory_namespace": SLUG_ID,
    "link_status": SPEC.get("link_status", "unchecked"),
    "license_verified": SPEC.get("license_verified", False),
    "license_detail": SPEC.get("license_detail", ""),
}


def is_zaylora_video_canvas_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def zaylora_video_canvas_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def zaylora_video_canvas_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def zaylora_video_canvas_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def zaylora_video_canvas_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_zaylora_video_canvas_available",
    "zaylora_video_canvas_get_info",
    "zaylora_video_canvas_memory_add",
    "zaylora_video_canvas_memory_search",
    "zaylora_video_canvas_run",
]
