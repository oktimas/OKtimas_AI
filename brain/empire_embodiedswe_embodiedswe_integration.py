"""EmbodiedSWE integration for OKTIMAS (6658/550) — data-synthesis.

Upstream : https://github.com/EmbodiedSWE/EmbodiedSWE
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | dataset_audit | filter | synthesize | dedup

What OKTIMAS does with it: Sim data generation with coding agent.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6658, 'slug': 'EmbodiedSWE/EmbodiedSWE', 'name': 'EmbodiedSWE', 'license': 'Apache-2.0', 'domain': 'data-synthesis', 'summary': 'Sim data generation with coding agent.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_embodiedswe_embodiedswe_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def embodiedswe_embodiedswe_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def embodiedswe_embodiedswe_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def embodiedswe_embodiedswe_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def embodiedswe_embodiedswe_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_embodiedswe_embodiedswe_available",
    "embodiedswe_embodiedswe_get_info",
    "embodiedswe_embodiedswe_memory_add",
    "embodiedswe_embodiedswe_memory_search",
    "embodiedswe_embodiedswe_run",
]
