"""neo4j integration for OKTIMAS (4073/550) — database.

Upstream : https://github.com/neo4j/neo4j
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | db_plan | db_schema_check | db_budget

What OKTIMAS does with it: Neo4j (neo4j) — deployment plans, schema checks and capacity budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4073, 'slug': 'neo4j/neo4j', 'name': 'neo4j', 'license': 'GPL-3.0', 'domain': 'database', 'summary': 'Neo4j (neo4j) — deployment plans, schema checks and capacity budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE.txt)'}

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


def is_neo4j_neo4j_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def neo4j_neo4j_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def neo4j_neo4j_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def neo4j_neo4j_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def neo4j_neo4j_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_neo4j_neo4j_available",
    "neo4j_neo4j_get_info",
    "neo4j_neo4j_memory_add",
    "neo4j_neo4j_memory_search",
    "neo4j_neo4j_run",
]
