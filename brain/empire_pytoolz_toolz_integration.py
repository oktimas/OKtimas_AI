"""toolz integration for OKTIMAS (1569/550) — fast-serde.

Upstream : https://github.com/pytoolz/toolz
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | table_transform_plan | serde_plan | schema_migration_plan

What OKTIMAS does with it: Functional utilities: curry, compose and streaming transforms.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1569, 'slug': 'pytoolz/toolz', 'name': 'toolz', 'license': 'BSD-3-Clause', 'domain': 'fast-serde', 'summary': 'Functional utilities: curry, compose and streaming transforms.', 'extra_ops': ['table_transform_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE.txt)'}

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


def is_pytoolz_toolz_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def pytoolz_toolz_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def pytoolz_toolz_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def pytoolz_toolz_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def pytoolz_toolz_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_pytoolz_toolz_available",
    "pytoolz_toolz_get_info",
    "pytoolz_toolz_memory_add",
    "pytoolz_toolz_memory_search",
    "pytoolz_toolz_run",
]
