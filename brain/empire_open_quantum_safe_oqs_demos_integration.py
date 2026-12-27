"""oqs-demos integration for OKTIMAS (4482/550) — post-quantum.

Upstream : https://github.com/open-quantum-safe/oqs-demos
License  : unverified
Tier     : native-offline
Ops      : demo | pqc_plan | kem_check | pqc_budget

What OKTIMAS does with it: oqs-demos (open-quantum-safe) — PQC migration plans, KEM/signature checks and key/size budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4482, 'slug': 'open-quantum-safe/oqs-demos', 'name': 'oqs-demos', 'license': 'unverified', 'domain': 'post-quantum', 'summary': 'oqs-demos (open-quantum-safe) — PQC migration plans, KEM/signature checks and key/size budgets.', 'link_status': 'unknown', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_open_quantum_safe_oqs_demos_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def open_quantum_safe_oqs_demos_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def open_quantum_safe_oqs_demos_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def open_quantum_safe_oqs_demos_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def open_quantum_safe_oqs_demos_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_open_quantum_safe_oqs_demos_available",
    "open_quantum_safe_oqs_demos_get_info",
    "open_quantum_safe_oqs_demos_memory_add",
    "open_quantum_safe_oqs_demos_memory_search",
    "open_quantum_safe_oqs_demos_run",
]
