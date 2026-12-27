"""Awesome-AITools integration for OKTIMAS (9730/550) — sandbox-runtime.

Upstream : https://github.com/ikaijua/Awesome-AITools
License  : CC-BY-4.0
Tier     : native-offline
Ops      : demo | sandbox_plan | isolation_check | exec_plan | mount_policy | egress_policy

What OKTIMAS does with it: Awesome-AITools (ikaijua) — sandbox isolation plans, egress checks and execution budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9730, 'slug': 'ikaijua/Awesome-AITools', 'name': 'Awesome-AITools', 'license': 'CC-BY-4.0', 'domain': 'sandbox-runtime', 'summary': 'Awesome-AITools (ikaijua) — sandbox isolation plans, egress checks and execution budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Creative Commons Attribution 4.0 International'}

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


def is_ikaijua_awesome_aitools_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ikaijua_awesome_aitools_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ikaijua_awesome_aitools_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ikaijua_awesome_aitools_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ikaijua_awesome_aitools_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ikaijua_awesome_aitools_available",
    "ikaijua_awesome_aitools_get_info",
    "ikaijua_awesome_aitools_memory_add",
    "ikaijua_awesome_aitools_memory_search",
    "ikaijua_awesome_aitools_run",
]
