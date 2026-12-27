"""Mustang Project integration for OKTIMAS (1076/550) — e-invoicing-tax.

Upstream : https://github.com/ZUGFeRD/mustangproject
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | invoice_format | id_check | tax_calc | fx_convert

What OKTIMAS does with it: ZUGFeRD/Factur-X generation and validation (Mustang Project).

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1076, 'slug': 'ZUGFeRD/mustangproject', 'name': 'Mustang Project', 'license': 'Apache-2.0', 'domain': 'e-invoicing-tax', 'summary': 'ZUGFeRD/Factur-X generation and validation (Mustang Project).', 'extra_ops': ['invoice_format'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_zugferd_mustangproject_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def zugferd_mustangproject_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def zugferd_mustangproject_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def zugferd_mustangproject_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def zugferd_mustangproject_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_zugferd_mustangproject_available",
    "zugferd_mustangproject_get_info",
    "zugferd_mustangproject_memory_add",
    "zugferd_mustangproject_memory_search",
    "zugferd_mustangproject_run",
]
