"""PolicyEngine US integration for OKTIMAS (1084/550) — e-invoicing-tax.

Upstream : https://github.com/PolicyEngine/policyengine-us
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | tax_calc | invoice_format | id_check | fx_convert

What OKTIMAS does with it: US tax and benefit microsimulation (PolicyEngine US).

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1084, 'slug': 'PolicyEngine/policyengine-us', 'name': 'PolicyEngine US', 'license': 'AGPL-3.0', 'domain': 'e-invoicing-tax', 'summary': 'US tax and benefit microsimulation (PolicyEngine US).', 'extra_ops': ['tax_calc'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE)'}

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


def is_policyengine_policyengine_us_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def policyengine_policyengine_us_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def policyengine_policyengine_us_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def policyengine_policyengine_us_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def policyengine_policyengine_us_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_policyengine_policyengine_us_available",
    "policyengine_policyengine_us_get_info",
    "policyengine_policyengine_us_memory_add",
    "policyengine_policyengine_us_memory_search",
    "policyengine_policyengine_us_run",
]
