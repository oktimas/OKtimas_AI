"""NetSPI/PowerUpSQL integration for OKTIMAS (8993/550) — active-directory-attack.

Upstream : https://github.com/NetSPI/PowerUpSQL
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | ad_attack_plan | ad_exposure_check | ad_sim_budget

What OKTIMAS does with it: PowerUpSQL (NetSPI) — AD attack-path plans, exposure checks and simulation budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8993, 'slug': 'NetSPI/PowerUpSQL', 'name': 'NetSPI/PowerUpSQL', 'license': 'BSD-3-Clause', 'domain': 'active-directory-attack', 'summary': 'PowerUpSQL (NetSPI) — AD attack-path plans, exposure checks and simulation budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE)'}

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


def is_netspi_powerupsql_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def netspi_powerupsql_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def netspi_powerupsql_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def netspi_powerupsql_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def netspi_powerupsql_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_netspi_powerupsql_available",
    "netspi_powerupsql_get_info",
    "netspi_powerupsql_memory_add",
    "netspi_powerupsql_memory_search",
    "netspi_powerupsql_run",
]
