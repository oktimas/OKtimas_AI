"""python-can-isotp integration for OKTIMAS (3863/550) — automotive-can.

Upstream : https://github.com/pylessard/python-can-isotp
License  : MIT
Tier     : native-offline
Ops      : demo | can_plan | dbc_check | bus_budget

What OKTIMAS does with it: Python-can-isotp (pylessard) — CAN integration plans, DBC validation and bus-load budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3863, 'slug': 'pylessard/python-can-isotp', 'name': 'python-can-isotp', 'license': 'MIT', 'domain': 'automotive-can', 'summary': 'Python-can-isotp (pylessard) — CAN integration plans, DBC validation and bus-load budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE.txt)'}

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


def is_pylessard_python_can_isotp_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def pylessard_python_can_isotp_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def pylessard_python_can_isotp_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def pylessard_python_can_isotp_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def pylessard_python_can_isotp_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_pylessard_python_can_isotp_available",
    "pylessard_python_can_isotp_get_info",
    "pylessard_python_can_isotp_memory_add",
    "pylessard_python_can_isotp_memory_search",
    "pylessard_python_can_isotp_run",
]
