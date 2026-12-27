"""enzymefinance/oyente integration for OKTIMAS (9023/550) — chain-security.

Upstream : https://github.com/enzymefinance/oyente
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | fuzz_scope_plan | invariant_plan | symbolic_plan | audit_report

What OKTIMAS does with it: oyente (enzymefinance) — contract fuzz scope, invariant plans and audit reports.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9023, 'slug': 'enzymefinance/oyente', 'name': 'enzymefinance/oyente', 'license': 'GPL-3.0', 'domain': 'chain-security', 'summary': 'oyente (enzymefinance) — contract fuzz scope, invariant plans and audit reports.', 'link_status': 'archived', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE)'}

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


def is_enzymefinance_oyente_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def enzymefinance_oyente_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def enzymefinance_oyente_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def enzymefinance_oyente_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def enzymefinance_oyente_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_enzymefinance_oyente_available",
    "enzymefinance_oyente_get_info",
    "enzymefinance_oyente_memory_add",
    "enzymefinance_oyente_memory_search",
    "enzymefinance_oyente_run",
]
