"""david942j/one_gadget integration for OKTIMAS (8952/550) — binary-exploitation.

Upstream : https://github.com/david942j/one_gadget
License  : MIT
Tier     : native-offline
Ops      : demo | binexp_plan | binexp_mitigation_check | binexp_budget

What OKTIMAS does with it: one_gadget (david942j) — exploit-dev plans, mitigations checks and toolchain budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8952, 'slug': 'david942j/one_gadget', 'name': 'david942j/one_gadget', 'license': 'MIT', 'domain': 'binary-exploitation', 'summary': 'one_gadget (david942j) — exploit-dev plans, mitigations checks and toolchain budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_david942j_one_gadget_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def david942j_one_gadget_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def david942j_one_gadget_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def david942j_one_gadget_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def david942j_one_gadget_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_david942j_one_gadget_available",
    "david942j_one_gadget_get_info",
    "david942j_one_gadget_memory_add",
    "david942j_one_gadget_memory_search",
    "david942j_one_gadget_run",
]
