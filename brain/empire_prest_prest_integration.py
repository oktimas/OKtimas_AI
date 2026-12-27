"""Prest integration for OKTIMAS (2791/550) — database.

Upstream : https://github.com/prest/prest
License  : MIT
Tier     : native-offline
Ops      : demo | api_test_plan | db_plan | db_schema_check | db_budget

What OKTIMAS does with it: Instant REST and MCP APIs for PostgreSQL and MySQL with CRUD, custom SQL routes, auth and ACL.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2791, 'slug': 'prest/prest', 'name': 'Prest', 'license': 'MIT', 'domain': 'database', 'summary': 'Instant REST and MCP APIs for PostgreSQL and MySQL with CRUD, custom SQL routes, auth and ACL.', 'extra_ops': ['api_test_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_prest_prest_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def prest_prest_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def prest_prest_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def prest_prest_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def prest_prest_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_prest_prest_available",
    "prest_prest_get_info",
    "prest_prest_memory_add",
    "prest_prest_memory_search",
    "prest_prest_run",
]
