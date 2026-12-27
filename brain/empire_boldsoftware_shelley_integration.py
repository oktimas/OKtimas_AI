"""Shelley integration for OKTIMAS (3607/550) — agent-architecture.

Upstream : https://github.com/boldsoftware/shelley
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Shelley is a coding agent.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3607, 'slug': 'boldsoftware/shelley', 'name': 'Shelley', 'license': 'NOASSERTION', 'domain': 'agent-architecture', 'summary': 'Shelley is a coding agent.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_boldsoftware_shelley_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def boldsoftware_shelley_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def boldsoftware_shelley_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def boldsoftware_shelley_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def boldsoftware_shelley_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_boldsoftware_shelley_available",
    "boldsoftware_shelley_get_info",
    "boldsoftware_shelley_memory_add",
    "boldsoftware_shelley_memory_search",
    "boldsoftware_shelley_run",
]
