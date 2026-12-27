"""ail-project/ail-framework integration for OKTIMAS (8773/550) — threat-intel.

Upstream : https://github.com/ail-project/ail-framework
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | ti_feed_plan | ti_object_check | ti_retention_budget | ti_sharing_matrix

What OKTIMAS does with it: AIL framework (ail-project) — intel feed plans, object/stix checks and sharing/retention budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8773, 'slug': 'ail-project/ail-framework', 'name': 'ail-project/ail-framework', 'license': 'AGPL-3.0', 'domain': 'threat-intel', 'summary': 'AIL framework (ail-project) — intel feed plans, object/stix checks and sharing/retention budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE)'}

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


def is_ail_project_ail_framework_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ail_project_ail_framework_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ail_project_ail_framework_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ail_project_ail_framework_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ail_project_ail_framework_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ail_project_ail_framework_available",
    "ail_project_ail_framework_get_info",
    "ail_project_ail_framework_memory_add",
    "ail_project_ail_framework_memory_search",
    "ail_project_ail_framework_run",
]
