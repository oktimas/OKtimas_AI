"""mythril integration for OKTIMAS (3504/550) — general.

Upstream : https://github.com/ConsenSysDiligence/mythril
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | compress

What OKTIMAS does with it: mythril open-source project with community support and documentation

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3504, 'slug': 'ConsenSysDiligence/mythril', 'name': 'mythril', 'license': 'MIT', 'domain': 'general', 'summary': 'mythril open-source project with community support and documentation', 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_consensysdiligence_mythril_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def consensysdiligence_mythril_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def consensysdiligence_mythril_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def consensysdiligence_mythril_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def consensysdiligence_mythril_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_consensysdiligence_mythril_available",
    "consensysdiligence_mythril_get_info",
    "consensysdiligence_mythril_memory_add",
    "consensysdiligence_mythril_memory_search",
    "consensysdiligence_mythril_run",
]
