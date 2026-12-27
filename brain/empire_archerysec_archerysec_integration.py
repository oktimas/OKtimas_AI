"""archerysec/archerysec integration for OKTIMAS (9144/550) — pentest-reporting.

Upstream : https://github.com/archerysec/archerysec
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | report_plan | report_schema_check | report_budget

What OKTIMAS does with it: archerysec (archerysec) — engagement report plans, finding-schema checks and report budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9144, 'slug': 'archerysec/archerysec', 'name': 'archerysec/archerysec', 'license': 'GPL-3.0', 'domain': 'pentest-reporting', 'summary': 'archerysec (archerysec) — engagement report plans, finding-schema checks and report budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE)'}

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


def is_archerysec_archerysec_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def archerysec_archerysec_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def archerysec_archerysec_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def archerysec_archerysec_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def archerysec_archerysec_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_archerysec_archerysec_available",
    "archerysec_archerysec_get_info",
    "archerysec_archerysec_memory_add",
    "archerysec_archerysec_memory_search",
    "archerysec_archerysec_run",
]
