"""jPOS integration for OKTIMAS (1318/550) — payments-ledger.

Upstream : https://github.com/jpos/jPOS
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | iso20022_plan | settlement_plan | ledger_post_plan | double_entry_check | ach_validate

What OKTIMAS does with it: ISO 8583 financial message library and switching framework.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1318, 'slug': 'jpos/jPOS', 'name': 'jPOS', 'license': 'AGPL-3.0', 'domain': 'payments-ledger', 'summary': 'ISO 8583 financial message library and switching framework.', 'extra_ops': ['iso20022_plan', 'settlement_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE)'}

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


def is_jpos_jpos_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jpos_jpos_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jpos_jpos_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jpos_jpos_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jpos_jpos_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jpos_jpos_available",
    "jpos_jpos_get_info",
    "jpos_jpos_memory_add",
    "jpos_jpos_memory_search",
    "jpos_jpos_run",
]
