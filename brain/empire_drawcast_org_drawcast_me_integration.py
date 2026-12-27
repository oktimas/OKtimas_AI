"""Drawcast Me integration for OKTIMAS (6501/550) — agent-architecture.

Upstream : https://github.com/drawcast-org/drawcast.me
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Give your agent a whiteboard.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6501, 'slug': 'drawcast-org/drawcast.me', 'name': 'Drawcast Me', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'Give your agent a whiteboard.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_drawcast_org_drawcast_me_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def drawcast_org_drawcast_me_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def drawcast_org_drawcast_me_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def drawcast_org_drawcast_me_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def drawcast_org_drawcast_me_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_drawcast_org_drawcast_me_available",
    "drawcast_org_drawcast_me_get_info",
    "drawcast_org_drawcast_me_memory_add",
    "drawcast_org_drawcast_me_memory_search",
    "drawcast_org_drawcast_me_run",
]
