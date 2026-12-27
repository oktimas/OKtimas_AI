"""CVEProject/cve-schema integration for OKTIMAS (8787/550) — vuln-management.

Upstream : https://github.com/CVEProject/cve-schema
License  : CC0-1.0
Tier     : native-offline
Ops      : demo | vuln_scan_plan | vuln_finding_check | vuln_sla_budget | vuln_scope_matrix

What OKTIMAS does with it: cve-schema (CVEProject) — scan scope plans, finding-quality checks and remediation SLA budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8787, 'slug': 'CVEProject/cve-schema', 'name': 'CVEProject/cve-schema', 'license': 'CC0-1.0', 'domain': 'vuln-management', 'summary': 'cve-schema (CVEProject) — scan scope plans, finding-quality checks and remediation SLA budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'CC0-1.0 (read from LICENSE.txt)'}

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


def is_cveproject_cve_schema_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def cveproject_cve_schema_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def cveproject_cve_schema_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def cveproject_cve_schema_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def cveproject_cve_schema_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_cveproject_cve_schema_available",
    "cveproject_cve_schema_get_info",
    "cveproject_cve_schema_memory_add",
    "cveproject_cve_schema_memory_search",
    "cveproject_cve_schema_run",
]
