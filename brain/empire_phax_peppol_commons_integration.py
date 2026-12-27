"""peppol-commons integration for OKTIMAS (1077/550) — e-invoicing-tax.

Upstream : https://github.com/phax/peppol-commons
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | invoice_format | id_check | tax_calc | fx_convert

What OKTIMAS does with it: Peppol BIS e-invoicing utilities (peppol-commons).

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1077, 'slug': 'phax/peppol-commons', 'name': 'peppol-commons', 'license': 'Apache-2.0', 'domain': 'e-invoicing-tax', 'summary': 'Peppol BIS e-invoicing utilities (peppol-commons).', 'extra_ops': ['invoice_format', 'id_check'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_phax_peppol_commons_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def phax_peppol_commons_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def phax_peppol_commons_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def phax_peppol_commons_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def phax_peppol_commons_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_phax_peppol_commons_available",
    "phax_peppol_commons_get_info",
    "phax_peppol_commons_memory_add",
    "phax_peppol_commons_memory_search",
    "phax_peppol_commons_run",
]
