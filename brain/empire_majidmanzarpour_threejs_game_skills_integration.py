"""Three.js Game Skills integration for OKTIMAS (2996/550) — web-3d.

Upstream : https://github.com/majidmanzarpour/threejs-game-skills
License  : MIT
Tier     : native-offline
Ops      : demo | skill_plan | scene_graph_plan | asset_check_3d | render_budget_3d

What OKTIMAS does with it: Agent skills for building playable, polished Three.js browser games with graphics, UI and QA.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2996, 'slug': 'majidmanzarpour/threejs-game-skills', 'name': 'Three.js Game Skills', 'license': 'MIT', 'domain': 'web-3d', 'summary': 'Agent skills for building playable, polished Three.js browser games with graphics, UI and QA.', 'extra_ops': ['skill_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_majidmanzarpour_threejs_game_skills_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def majidmanzarpour_threejs_game_skills_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def majidmanzarpour_threejs_game_skills_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def majidmanzarpour_threejs_game_skills_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def majidmanzarpour_threejs_game_skills_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_majidmanzarpour_threejs_game_skills_available",
    "majidmanzarpour_threejs_game_skills_get_info",
    "majidmanzarpour_threejs_game_skills_memory_add",
    "majidmanzarpour_threejs_game_skills_memory_search",
    "majidmanzarpour_threejs_game_skills_run",
]
