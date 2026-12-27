"""qutip integration for OKTIMAS (3765/550) — quantum-computing.

Upstream : https://github.com/qutip/qutip
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | circuit_plan | qubit_budget | quantum_backend_matrix

What OKTIMAS does with it: Qutip (qutip) — circuit plans, qubit/depth budgets and backend matrices.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3765, 'slug': 'qutip/qutip', 'name': 'qutip', 'license': 'BSD-3-Clause', 'domain': 'quantum-computing', 'summary': 'Qutip (qutip) — circuit plans, qubit/depth budgets and backend matrices.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE.txt)'}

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


def is_qutip_qutip_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def qutip_qutip_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def qutip_qutip_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def qutip_qutip_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def qutip_qutip_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_qutip_qutip_available",
    "qutip_qutip_get_info",
    "qutip_qutip_memory_add",
    "qutip_qutip_memory_search",
    "qutip_qutip_run",
]
