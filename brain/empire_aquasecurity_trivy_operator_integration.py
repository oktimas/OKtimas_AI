"""aquasecurity/trivy-operator integration for OKTIMAS (8797/550) — kubernetes.

Upstream : https://github.com/aquasecurity/trivy-operator
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | k8s_plan | manifest_check | cluster_budget

What OKTIMAS does with it: trivy-operator (aquasecurity) — cluster plans, manifest checks and capacity budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8797, 'slug': 'aquasecurity/trivy-operator', 'name': 'aquasecurity/trivy-operator', 'license': 'Apache-2.0', 'domain': 'kubernetes', 'summary': 'trivy-operator (aquasecurity) — cluster plans, manifest checks and capacity budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_aquasecurity_trivy_operator_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def aquasecurity_trivy_operator_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def aquasecurity_trivy_operator_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def aquasecurity_trivy_operator_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def aquasecurity_trivy_operator_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_aquasecurity_trivy_operator_available",
    "aquasecurity_trivy_operator_get_info",
    "aquasecurity_trivy_operator_memory_add",
    "aquasecurity_trivy_operator_memory_search",
    "aquasecurity_trivy_operator_run",
]
