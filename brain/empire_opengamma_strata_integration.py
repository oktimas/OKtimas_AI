"""OpenGamma Strata integration for OKTIMAS (1321/550) — payments-ledger.

Upstream : https://github.com/OpenGamma/Strata
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | settlement_plan | double_entry_check | ledger_post_plan | ach_validate | iso20022_plan

What OKTIMAS does with it: Analytics library for pricing, risk and market data.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1321, 'slug': 'OpenGamma/Strata', 'name': 'OpenGamma Strata', 'license': 'Apache-2.0', 'domain': 'payments-ledger', 'summary': 'Analytics library for pricing, risk and market data.', 'extra_ops': ['settlement_plan', 'double_entry_check'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE.txt)'}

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


def is_opengamma_strata_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def opengamma_strata_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def opengamma_strata_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def opengamma_strata_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def opengamma_strata_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_opengamma_strata_available",
    "opengamma_strata_get_info",
    "opengamma_strata_memory_add",
    "opengamma_strata_memory_search",
    "opengamma_strata_run",
]
