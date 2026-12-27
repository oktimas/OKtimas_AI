"""can-isotp integration for OKTIMAS (3870/550) — automotive-can.

Upstream : https://github.com/hartkopp/can-isotp
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | can_plan | dbc_check | bus_budget

What OKTIMAS does with it: Can-isotp (hartkopp) — CAN integration plans, DBC validation and bus-load budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3870, 'slug': 'hartkopp/can-isotp', 'name': 'can-isotp', 'license': 'BSD-3-Clause', 'domain': 'automotive-can', 'summary': 'Can-isotp (hartkopp) — CAN integration plans, DBC validation and bus-load budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from COPYING)'}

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


def is_hartkopp_can_isotp_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def hartkopp_can_isotp_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def hartkopp_can_isotp_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def hartkopp_can_isotp_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def hartkopp_can_isotp_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_hartkopp_can_isotp_available",
    "hartkopp_can_isotp_get_info",
    "hartkopp_can_isotp_memory_add",
    "hartkopp_can_isotp_memory_search",
    "hartkopp_can_isotp_run",
]
