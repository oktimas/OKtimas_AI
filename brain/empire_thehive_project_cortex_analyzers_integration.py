"""Cortex Analyzers integration for OKTIMAS (3420/550) — geo-spatial.

Upstream : https://github.com/TheHive-Project/Cortex-Analyzers
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | tile_index | geojson_check | reproject_plan

What OKTIMAS does with it: Cortex Analyzers Repository for threat intelligence automation

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3420, 'slug': 'TheHive-Project/Cortex-Analyzers', 'name': 'Cortex Analyzers', 'license': 'AGPL-3.0', 'domain': 'geo-spatial', 'summary': 'Cortex Analyzers Repository for threat intelligence automation', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE)'}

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


def is_thehive_project_cortex_analyzers_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def thehive_project_cortex_analyzers_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def thehive_project_cortex_analyzers_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def thehive_project_cortex_analyzers_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def thehive_project_cortex_analyzers_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_thehive_project_cortex_analyzers_available",
    "thehive_project_cortex_analyzers_get_info",
    "thehive_project_cortex_analyzers_memory_add",
    "thehive_project_cortex_analyzers_memory_search",
    "thehive_project_cortex_analyzers_run",
]
