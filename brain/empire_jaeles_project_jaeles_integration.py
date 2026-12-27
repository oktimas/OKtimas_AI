"""jaeles-project/jaeles integration for OKTIMAS (9198/550) — vuln-management.

Upstream : https://github.com/jaeles-project/jaeles
License  : MIT
Tier     : native-offline
Ops      : demo | vuln_scan_plan | vuln_finding_check | vuln_sla_budget | vuln_scope_matrix

What OKTIMAS does with it: jaeles (jaeles-project) — scan scope plans, finding-quality checks and remediation SLA budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9198, 'slug': 'jaeles-project/jaeles', 'name': 'jaeles-project/jaeles', 'license': 'MIT', 'domain': 'vuln-management', 'summary': 'jaeles (jaeles-project) — scan scope plans, finding-quality checks and remediation SLA budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_jaeles_project_jaeles_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jaeles_project_jaeles_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jaeles_project_jaeles_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jaeles_project_jaeles_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jaeles_project_jaeles_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jaeles_project_jaeles_available",
    "jaeles_project_jaeles_get_info",
    "jaeles_project_jaeles_memory_add",
    "jaeles_project_jaeles_memory_search",
    "jaeles_project_jaeles_run",
]
