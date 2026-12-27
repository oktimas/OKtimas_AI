"""spark2014 integration for OKTIMAS (4244/550) — formal-methods.

Upstream : https://github.com/AdaCore/spark2014
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | proof_plan | property_check | proof_budget

What OKTIMAS does with it: spark2014 (AdaCore) — proof/spec plans, property checks and verification-effort budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4244, 'slug': 'AdaCore/spark2014', 'name': 'spark2014', 'license': 'GPL-3.0', 'domain': 'formal-methods', 'summary': 'spark2014 (AdaCore) — proof/spec plans, property checks and verification-effort budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE)'}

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


def is_adacore_spark2014_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def adacore_spark2014_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def adacore_spark2014_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def adacore_spark2014_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def adacore_spark2014_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_adacore_spark2014_available",
    "adacore_spark2014_get_info",
    "adacore_spark2014_memory_add",
    "adacore_spark2014_memory_search",
    "adacore_spark2014_run",
]
