"""orm integration for OKTIMAS (9301/550) — orm-migration.

Upstream : https://github.com/prisma/orm
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | orm_plan | migration_check | orm_budget

What OKTIMAS does with it: orm (prisma) — model plan, migration safety check and index budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9301, 'slug': 'prisma/orm', 'name': 'orm', 'license': 'Apache-2.0', 'domain': 'orm-migration', 'summary': 'orm (prisma) — model plan, migration safety check and index budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'LICENSE: Apache License'}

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


def is_prisma_orm_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def prisma_orm_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def prisma_orm_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def prisma_orm_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def prisma_orm_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_prisma_orm_available",
    "prisma_orm_get_info",
    "prisma_orm_memory_add",
    "prisma_orm_memory_search",
    "prisma_orm_run",
]
