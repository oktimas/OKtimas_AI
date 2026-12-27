"""Connectors integration for OKTIMAS (6153/550) — prompt-optimization.

Upstream : https://github.com/zapier/connectors
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Connect your agent to the apps you already use - with or without Zapier.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6153, 'slug': 'zapier/connectors', 'name': 'Connectors', 'license': 'NOASSERTION', 'domain': 'prompt-optimization', 'summary': 'Connect your agent to the apps you already use - with or without Zapier.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_zapier_connectors_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def zapier_connectors_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def zapier_connectors_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def zapier_connectors_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def zapier_connectors_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_zapier_connectors_available",
    "zapier_connectors_get_info",
    "zapier_connectors_memory_add",
    "zapier_connectors_memory_search",
    "zapier_connectors_run",
]
