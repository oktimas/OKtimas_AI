"""VideoAgent integration for OKTIMAS (78 · HKUDS/VideoAgent) — video.

Upstream : https://github.com/HKUDS/VideoAgent
License  : MIT
Tier     : native-offline
Ops      : demo | transcode_plan | scene_split | render_plan

What OKTIMAS does with it: [EMNLP2026] "VideoAgent: All-in-One Agentic Framework for Video Understanding and Editing, and Remaking" — transcode plans, scene splits and render budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'HKUDS/VideoAgent', 'name': 'VideoAgent', 'license': 'MIT', 'domain': 'video', 'summary': '[EMNLP2026] "VideoAgent: All-in-One Agentic Framework for Video Understanding and Editing, and Remaking" — transcode plans, scene splits and render budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 78, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/HKUDS/VideoAgent', 'stars': 2256, 'language': 'Python', 'size_kb': 143228, 'default_branch': 'main', 'pushed_at': '2026-12-19T16:14:47Z', 'archived': False, 'w2': True, 'num': 10422}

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
    "stars": SPEC.get("stars", 0),
    "language": SPEC.get("language", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_hkuds_videoagent_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def hkuds_videoagent_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def hkuds_videoagent_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def hkuds_videoagent_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def hkuds_videoagent_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_hkuds_videoagent_available", "hkuds_videoagent_get_info",
    "hkuds_videoagent_memory_add", "hkuds_videoagent_memory_search", "hkuds_videoagent_run",
]
