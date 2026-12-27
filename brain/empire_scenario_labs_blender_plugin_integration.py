"""Blender Plugin integration for OKTIMAS (231 · scenario-labs/blender-plugin) — 3d-cad.

Upstream : https://github.com/scenario-labs/blender-plugin
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | mesh_plan | cad_format_check | cad_export_plan

What OKTIMAS does with it: Scenario for Blender: AI images, video, 3D and PBR materials in the viewport, plus a local MCP server for agents. Blender 5.0+ extension, GPL-3.0-or-later. — mesh plans, CAD format checks and export plans.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'scenario-labs/blender-plugin', 'name': 'Blender Plugin', 'license': 'GPL-3.0', 'domain': '3d-cad', 'summary': 'Scenario for Blender: AI images, video, 3D and PBR materials in the viewport, plus a local MCP server for agents. Blender 5.0+ extension, GPL-3.0-or-later. — mesh plans, CAD format checks and export plans.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'GNU General Public License v3.0', 'link_status': 'ok', 'user_num': 231, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/scenario-labs/blender-plugin', 'stars': 2036, 'language': 'Python', 'size_kb': 97352, 'default_branch': 'main', 'pushed_at': '2026-12-18T19:06:50Z', 'archived': False, 'w2': True, 'num': 10562}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "stars": SPEC.get("stars", 0),
    "language": SPEC.get("language", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_scenario_labs_blender_plugin_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def scenario_labs_blender_plugin_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def scenario_labs_blender_plugin_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def scenario_labs_blender_plugin_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def scenario_labs_blender_plugin_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_scenario_labs_blender_plugin_available", "scenario_labs_blender_plugin_get_info",
    "scenario_labs_blender_plugin_memory_add", "scenario_labs_blender_plugin_memory_search", "scenario_labs_blender_plugin_run",
]
