"""cockroachdb/demo-movr integration for OKTIMAS (6952/550) — database.

Upstream : https://github.com/cockroachdb/movr
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | db_plan | db_schema_check | db_budget

What OKTIMAS does with it: Demo Movr (cockroachdb) — schema/index plans, migration checks and storage budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6952, 'slug': 'cockroachdb/movr', 'name': 'cockroachdb/demo-movr', 'license': 'Apache-2.0', 'domain': 'database', 'summary': 'Demo Movr (cockroachdb) — schema/index plans, migration checks and storage budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_cockroachdb_movr_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def cockroachdb_movr_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def cockroachdb_movr_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def cockroachdb_movr_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def cockroachdb_movr_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_cockroachdb_movr_available",
    "cockroachdb_movr_get_info",
    "cockroachdb_movr_memory_add",
    "cockroachdb_movr_memory_search",
    "cockroachdb_movr_run",
]
