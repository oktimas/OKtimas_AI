"""ALAMODE integration for OKTIMAS (5253/550) — materials-md.

Upstream : https://github.com/ttadano/alamode
License  : MIT
Tier     : native-offline
Ops      : demo | md_plan | md_system_check | md_budget

What OKTIMAS does with it: ALAMODE (ttadano) — molecular-dynamics/phonon system planning, timestep and sampling budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5253, 'slug': 'ttadano/alamode', 'name': 'ALAMODE', 'license': 'MIT', 'domain': 'materials-md', 'summary': 'ALAMODE (ttadano) — molecular-dynamics/phonon system planning, timestep and sampling budgets.', 'link_status': 'redirect', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE.txt)'}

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


def is_ttadano_alamode_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ttadano_alamode_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ttadano_alamode_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ttadano_alamode_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ttadano_alamode_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ttadano_alamode_available",
    "ttadano_alamode_get_info",
    "ttadano_alamode_memory_add",
    "ttadano_alamode_memory_search",
    "ttadano_alamode_run",
]
