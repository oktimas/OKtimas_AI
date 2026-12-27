"""ComplianceAsCode integration for OKTIMAS (1619/550) — compliance-audit.

Upstream : https://github.com/ComplianceAsCode/content
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | audit_plan | control_map | oscal_check

What OKTIMAS does with it: Machine-readable security baselines with automated remediation.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1619, 'slug': 'ComplianceAsCode/content', 'name': 'ComplianceAsCode', 'license': 'BSD-3-Clause', 'domain': 'compliance-audit', 'summary': 'Machine-readable security baselines with automated remediation.', 'extra_ops': ['audit_plan', 'control_map'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE)'}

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


def is_complianceascode_content_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def complianceascode_content_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def complianceascode_content_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def complianceascode_content_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def complianceascode_content_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_complianceascode_content_available",
    "complianceascode_content_get_info",
    "complianceascode_content_memory_add",
    "complianceascode_content_memory_search",
    "complianceascode_content_run",
]
