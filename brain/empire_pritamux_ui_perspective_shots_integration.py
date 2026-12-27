"""UI Perspective Shots integration for OKTIMAS (7511/550) — prompt-optimization.

Upstream : https://github.com/pritamux/ui-perspective-shots
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: An agent skill for launch videos and stills of a product's real UI on a tilted plane: captured DOM, mock data, a 3D camera with depth of field, rendered frame by frame.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7511, 'slug': 'pritamux/ui-perspective-shots', 'name': 'UI Perspective Shots', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': "An agent skill for launch videos and stills of a product's real UI on a tilted plane: captured DOM, mock data, a 3D camera with depth of field, rendered frame by frame.", 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_pritamux_ui_perspective_shots_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def pritamux_ui_perspective_shots_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def pritamux_ui_perspective_shots_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def pritamux_ui_perspective_shots_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def pritamux_ui_perspective_shots_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_pritamux_ui_perspective_shots_available",
    "pritamux_ui_perspective_shots_get_info",
    "pritamux_ui_perspective_shots_memory_add",
    "pritamux_ui_perspective_shots_memory_search",
    "pritamux_ui_perspective_shots_run",
]
