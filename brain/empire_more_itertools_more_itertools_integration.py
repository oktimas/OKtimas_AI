"""more-itertools integration for OKTIMAS (1570/550) — fast-serde.

Upstream : https://github.com/more-itertools/more-itertools
License  : MIT
Tier     : native-offline
Ops      : demo | table_transform_plan | serde_plan | schema_migration_plan

What OKTIMAS does with it: Extended iteration recipes beyond the standard library.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1570, 'slug': 'more-itertools/more-itertools', 'name': 'more-itertools', 'license': 'MIT', 'domain': 'fast-serde', 'summary': 'Extended iteration recipes beyond the standard library.', 'extra_ops': ['table_transform_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_more_itertools_more_itertools_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def more_itertools_more_itertools_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def more_itertools_more_itertools_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def more_itertools_more_itertools_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def more_itertools_more_itertools_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_more_itertools_more_itertools_available",
    "more_itertools_more_itertools_get_info",
    "more_itertools_more_itertools_memory_add",
    "more_itertools_more_itertools_memory_search",
    "more_itertools_more_itertools_run",
]
