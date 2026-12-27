"""matanolabs/matano integration for OKTIMAS (8741/550) — siem.

Upstream : https://github.com/matanolabs/matano
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | siem_source_plan | siem_parse_check | siem_ingest_budget | siem_retention_matrix

What OKTIMAS does with it: Matano (matanolabs) — log-source plans, parse checks and ingest/retention budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8741, 'slug': 'matanolabs/matano', 'name': 'matanolabs/matano', 'license': 'Apache-2.0', 'domain': 'siem', 'summary': 'Matano (matanolabs) — log-source plans, parse checks and ingest/retention budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_matanolabs_matano_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def matanolabs_matano_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def matanolabs_matano_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def matanolabs_matano_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def matanolabs_matano_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_matanolabs_matano_available",
    "matanolabs_matano_get_info",
    "matanolabs_matano_memory_add",
    "matanolabs_matano_memory_search",
    "matanolabs_matano_run",
]
