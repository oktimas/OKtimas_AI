"""ShowUI integration for OKTIMAS (296 · showlab/ShowUI) — computer-use.

Upstream : https://github.com/showlab/ShowUI
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | computer_plan | action_check | vision_budget

What OKTIMAS does with it: [CVPR 2025] Open-source, End-to-end, Vision-Language-Action model for GUI Agent & Computer Use. — computer-use task plans and screen-vision budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'showlab/ShowUI', 'name': 'ShowUI', 'license': 'Apache-2.0', 'domain': 'computer-use', 'summary': '[CVPR 2025] Open-source, End-to-end, Vision-Language-Action model for GUI Agent & Computer Use. — computer-use task plans and screen-vision budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'Apache License 2.0', 'link_status': 'ok', 'user_num': 296, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/showlab/ShowUI', 'stars': 1939, 'language': 'Python', 'size_kb': 28276, 'default_branch': 'main', 'pushed_at': '2026-04-24T07:16:50Z', 'archived': False, 'w2': True, 'num': 10624}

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


def is_showlab_showui_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def showlab_showui_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def showlab_showui_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def showlab_showui_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def showlab_showui_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_showlab_showui_available", "showlab_showui_get_info",
    "showlab_showui_memory_add", "showlab_showui_memory_search", "showlab_showui_run",
]
