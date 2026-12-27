"""Open Sunsama integration for OKTIMAS (6023/550) — planning.

Upstream : https://github.com/kaijiabo/open-sunsama
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | plan | score | config_review

What OKTIMAS does with it: Open-source daily planner & time-blocking alternative to Sunsama, Motion, and Akiflow. Kanban board, 2-way calendar sync, focus timer, 51-tool hosted MCP server (OAuth 2.1, Glama A), REST API, Docker self-hosting.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6023, 'slug': 'kaijiabo/open-sunsama', 'name': 'Open Sunsama', 'license': 'NOASSERTION', 'domain': 'planning', 'summary': 'Open-source daily planner & time-blocking alternative to Sunsama, Motion, and Akiflow. Kanban board, 2-way calendar sync, focus timer, 51-tool hosted MCP server (OAuth 2.1, Glama A), REST API, Docker self-hosting.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_kaijiabo_open_sunsama_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def kaijiabo_open_sunsama_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def kaijiabo_open_sunsama_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def kaijiabo_open_sunsama_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def kaijiabo_open_sunsama_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_kaijiabo_open_sunsama_available",
    "kaijiabo_open_sunsama_get_info",
    "kaijiabo_open_sunsama_memory_add",
    "kaijiabo_open_sunsama_memory_search",
    "kaijiabo_open_sunsama_run",
]
