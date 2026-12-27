"""Kube Hunter Extra integration for OKTIMAS (7417/550) — supply-chain.

Upstream : https://github.com/aquasecurity/kube-hunter-extra
License  : GPL-2.0
Tier     : native-offline
Ops      : demo | sbom_plan | vuln_match | policy_gate

What OKTIMAS does with it: Kube Hunter Extra (aquasecurity) — SBOM plan, vulnerability matching and policy gates.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7417, 'slug': 'aquasecurity/kube-hunter-extra', 'name': 'Kube Hunter Extra', 'license': 'GPL-2.0', 'domain': 'supply-chain', 'summary': 'Kube Hunter Extra (aquasecurity) — SBOM plan, vulnerability matching and policy gates.', 'link_status': 'redirect', 'canonical_url': 'https://github.com/aquasecurity/kube-hunter-plugins', 'license_verified': True, 'license_detail': 'GPL-2.0 (read from LICENSE)'}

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
"canonical_url": SPEC["canonical_url"],}


def is_aquasecurity_kube_hunter_extra_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def aquasecurity_kube_hunter_extra_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def aquasecurity_kube_hunter_extra_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def aquasecurity_kube_hunter_extra_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def aquasecurity_kube_hunter_extra_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_aquasecurity_kube_hunter_extra_available",
    "aquasecurity_kube_hunter_extra_get_info",
    "aquasecurity_kube_hunter_extra_memory_add",
    "aquasecurity_kube_hunter_extra_memory_search",
    "aquasecurity_kube_hunter_extra_run",
]
