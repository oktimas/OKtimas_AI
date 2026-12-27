"""Code2Video integration for OKTIMAS (397/463) — video-editing.

Upstream : https://github.com/showlab/Code2Video
License  : MIT (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | edit_plan | render_budget | timeline_check

What OKTIMAS does with it: Code2Video (showlab) — edit plan, timeline/media check and render budget.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared impl module; no upstream source is
copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10152, 'slug': 'showlab/Code2Video', 'name': 'Code2Video', 'license': 'MIT', 'domain': 'video-editing', 'summary': 'Code2Video (showlab) — edit plan, timeline/media check and render budget.', 'extra_ops': [], 'link_status': 'ok', 'license_verified': False, 'license_source': 'api-metadata', 'license_detail': '', 'user_num': 397, 'list_id': '650n', 'source': 'user list 650n (2026-12-19)', 'flag': '', 'resolution': 'direct', 'url': 'https://github.com/showlab/Code2Video'}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "license_source": SPEC.get("license_source", "none"),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_showlab_code2video_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def showlab_code2video_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def showlab_code2video_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def showlab_code2video_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def showlab_code2video_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_showlab_code2video_available",
    "showlab_code2video_get_info",
    "showlab_code2video_memory_add",
    "showlab_code2video_memory_search",
    "showlab_code2video_run",
]
