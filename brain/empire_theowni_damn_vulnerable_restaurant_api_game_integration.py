"""theowni/Damn-Vulnerable-RESTaurant-API-Game integration for OKTIMAS (9124/550) — vuln-lab.

Upstream : https://github.com/theowni/Damn-Vulnerable-RESTaurant-API-Game
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | lab_deploy_plan | lab_target_check | lab_budget | lab_matrix

What OKTIMAS does with it: Damn-Vulnerable-RESTaurant-API-Game (theowni) — lab deployment plans, target safety checks and lab budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9124, 'slug': 'theowni/Damn-Vulnerable-RESTaurant-API-Game', 'name': 'theowni/Damn-Vulnerable-RESTaurant-API-Game', 'license': 'GPL-3.0', 'domain': 'vuln-lab', 'summary': 'Damn-Vulnerable-RESTaurant-API-Game (theowni) — lab deployment plans, target safety checks and lab budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE)'}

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


def is_theowni_damn_vulnerable_restaurant_api_game_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def theowni_damn_vulnerable_restaurant_api_game_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def theowni_damn_vulnerable_restaurant_api_game_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def theowni_damn_vulnerable_restaurant_api_game_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def theowni_damn_vulnerable_restaurant_api_game_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_theowni_damn_vulnerable_restaurant_api_game_available",
    "theowni_damn_vulnerable_restaurant_api_game_get_info",
    "theowni_damn_vulnerable_restaurant_api_game_memory_add",
    "theowni_damn_vulnerable_restaurant_api_game_memory_search",
    "theowni_damn_vulnerable_restaurant_api_game_run",
]
