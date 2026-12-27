"""greptimedb integration for OKTIMAS (9658/550) — data-platform.

Upstream : https://github.com/GreptimeTeam/greptimedb
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | partition_plan | compaction_plan | table_design | query_cost

What OKTIMAS does with it: Greptimedb (GreptimeTeam) — native planning, validation and estimation over the public contract.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9658, 'slug': 'GreptimeTeam/greptimedb', 'name': 'greptimedb', 'license': 'Apache-2.0', 'domain': 'data-platform', 'summary': 'Greptimedb (GreptimeTeam) — native planning, validation and estimation over the public contract.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_greptimeteam_greptimedb_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def greptimeteam_greptimedb_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def greptimeteam_greptimedb_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def greptimeteam_greptimedb_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def greptimeteam_greptimedb_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_greptimeteam_greptimedb_available",
    "greptimeteam_greptimedb_get_info",
    "greptimeteam_greptimedb_memory_add",
    "greptimeteam_greptimedb_memory_search",
    "greptimeteam_greptimedb_run",
]
