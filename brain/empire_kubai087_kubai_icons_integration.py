"""Kubai Icons integration for OKTIMAS (202 · kubai087/kubai-icons) — agent-skills.

Upstream : https://github.com/kubai087/kubai-icons
License  : NOASSERTION (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | skill_plan | skill_manifest_check | skill_token_budget | skill_matrix

What OKTIMAS does with it: An agent skill that draws animated icons in one consistent style, for Claude Code, Codex and other coding agents. Comes with 5,300+ open-source icons for React, Vue, Svelte, Solid, SwiftUI… — agent-skill manifest checks, trigger planning and context budget.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'kubai087/kubai-icons', 'name': 'Kubai Icons', 'license': 'NOASSERTION', 'domain': 'agent-skills', 'summary': 'An agent skill that draws animated icons in one consistent style, for Claude Code, Codex and other coding agents. Comes with 5,300+ open-source icons for React, Vue, Svelte, Solid, SwiftUI… — agent-skill manifest checks, trigger planning and context budget.', 'extra_ops': [], 'license_verified': False, 'license_detail': 'Kubai Icons License', 'link_status': 'ok', 'user_num': 202, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/kubai087/kubai-icons', 'stars': 2230, 'language': 'JavaScript', 'size_kb': 63446, 'default_branch': 'master', 'pushed_at': '2026-12-20T12:33:06Z', 'archived': False, 'w2': True, 'num': 10534}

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


def is_kubai087_kubai_icons_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def kubai087_kubai_icons_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def kubai087_kubai_icons_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def kubai087_kubai_icons_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def kubai087_kubai_icons_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_kubai087_kubai_icons_available", "kubai087_kubai_icons_get_info",
    "kubai087_kubai_icons_memory_add", "kubai087_kubai_icons_memory_search", "kubai087_kubai_icons_run",
]
