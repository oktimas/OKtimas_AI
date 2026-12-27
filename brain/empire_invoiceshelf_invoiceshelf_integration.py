"""InvoiceShelf integration for OKTIMAS (9277/550) — e-invoicing-tax.

Upstream : https://github.com/InvoiceShelf/InvoiceShelf
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | invoice_format | id_check | tax_calc | fx_convert

What OKTIMAS does with it: InvoiceShelf — self-hosted invoicing and expense app: invoice format, ID check, tax calc and FX convert. AGPL-3.0: attribution only, no upstream code copied.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9277, 'slug': 'InvoiceShelf/InvoiceShelf', 'name': 'InvoiceShelf', 'license': 'AGPL-3.0', 'domain': 'e-invoicing-tax', 'summary': 'InvoiceShelf — self-hosted invoicing and expense app: invoice format, ID check, tax calc and FX convert. AGPL-3.0: attribution only, no upstream code copied.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE)'}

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


def is_invoiceshelf_invoiceshelf_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def invoiceshelf_invoiceshelf_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def invoiceshelf_invoiceshelf_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def invoiceshelf_invoiceshelf_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def invoiceshelf_invoiceshelf_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_invoiceshelf_invoiceshelf_available",
    "invoiceshelf_invoiceshelf_get_info",
    "invoiceshelf_invoiceshelf_memory_add",
    "invoiceshelf_invoiceshelf_memory_search",
    "invoiceshelf_invoiceshelf_run",
]
