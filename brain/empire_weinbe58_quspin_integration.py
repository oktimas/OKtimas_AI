"""QuSpin integration for OKTIMAS (3766/550) — quantum-manybody.

Upstream : https://github.com/weinbe58/QuSpin
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | manybody_plan | bond_budget | manybody_check

What OKTIMAS does with it: QuSpin (weinbe58) — many-body calculation plans, bond-dimension budgets and model checks.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3766, 'slug': 'weinbe58/QuSpin', 'name': 'QuSpin', 'license': 'BSD-3-Clause', 'domain': 'quantum-manybody', 'summary': 'QuSpin (weinbe58) — many-body calculation plans, bond-dimension budgets and model checks.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE.rst)'}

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


def is_weinbe58_quspin_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def weinbe58_quspin_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def weinbe58_quspin_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def weinbe58_quspin_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def weinbe58_quspin_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_weinbe58_quspin_available",
    "weinbe58_quspin_get_info",
    "weinbe58_quspin_memory_add",
    "weinbe58_quspin_memory_search",
    "weinbe58_quspin_run",
]
