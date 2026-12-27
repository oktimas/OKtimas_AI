"""Adyen Java Api Library integration for OKTIMAS (7455/550) — payments-ledger.

Upstream : https://github.com/Adyen/adyen-java-api-library
License  : MIT
Tier     : native-offline
Ops      : demo | ledger_post_plan | double_entry_check | settlement_plan | ach_validate | iso20022_plan

What OKTIMAS does with it: Adyen Java Api Library (Adyen) — ledger/payment plans with double-entry and settlement checks.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7455, 'slug': 'Adyen/adyen-java-api-library', 'name': 'Adyen Java Api Library', 'license': 'MIT', 'domain': 'payments-ledger', 'summary': 'Adyen Java Api Library (Adyen) — ledger/payment plans with double-entry and settlement checks.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_adyen_adyen_java_api_library_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def adyen_adyen_java_api_library_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def adyen_adyen_java_api_library_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def adyen_adyen_java_api_library_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def adyen_adyen_java_api_library_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_adyen_adyen_java_api_library_available",
    "adyen_adyen_java_api_library_get_info",
    "adyen_adyen_java_api_library_memory_add",
    "adyen_adyen_java_api_library_memory_search",
    "adyen_adyen_java_api_library_run",
]
