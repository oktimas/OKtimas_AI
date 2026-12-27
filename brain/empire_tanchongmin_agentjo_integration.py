"""Agentjo integration for OKTIMAS (6908/550) — agent-architecture.

Upstream : https://github.com/tanchongmin/agentjo
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Towards Human-Friendly, Fast Learning and Adaptable Agent Communities.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6908, 'slug': 'tanchongmin/agentjo', 'name': 'Agentjo', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'Towards Human-Friendly, Fast Learning and Adaptable Agent Communities.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_tanchongmin_agentjo_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def tanchongmin_agentjo_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def tanchongmin_agentjo_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def tanchongmin_agentjo_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def tanchongmin_agentjo_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_tanchongmin_agentjo_available",
    "tanchongmin_agentjo_get_info",
    "tanchongmin_agentjo_memory_add",
    "tanchongmin_agentjo_memory_search",
    "tanchongmin_agentjo_run",
]
