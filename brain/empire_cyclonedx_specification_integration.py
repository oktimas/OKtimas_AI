"""specification integration for OKTIMAS (7810/550) — supply-chain.

Upstream : https://github.com/CycloneDX/specification
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | sbom_plan | vuln_match | policy_gate

What OKTIMAS does with it: Specification (CycloneDX) — SBOM plans, vulnerability matching and policy gates.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7810, 'slug': 'CycloneDX/specification', 'name': 'specification', 'license': 'Apache-2.0', 'domain': 'supply-chain', 'summary': 'Specification (CycloneDX) — SBOM plans, vulnerability matching and policy gates.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (LICENSE fetched from master)'}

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


def is_cyclonedx_specification_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def cyclonedx_specification_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def cyclonedx_specification_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def cyclonedx_specification_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def cyclonedx_specification_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_cyclonedx_specification_available",
    "cyclonedx_specification_get_info",
    "cyclonedx_specification_memory_add",
    "cyclonedx_specification_memory_search",
    "cyclonedx_specification_run",
]
