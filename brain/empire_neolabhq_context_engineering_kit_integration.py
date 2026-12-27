"""Context Engineering Kit integration for OKTIMAS (342 · NeoLabHQ/context-engineering-kit) — agent-skills.

Upstream : https://github.com/NeoLabHQ/context-engineering-kit
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | skill_plan | skill_manifest_check | skill_token_budget | skill_matrix

What OKTIMAS does with it: Hand-crafted Claude Code Skills focused on improving agent results quality. Compatible with OpenCode, Cursor, Antigravity, Gemini CLI, and others. Includes CodeRabbit open-source… — agent-skill manifest checks, trigger planning and context budget.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'NeoLabHQ/context-engineering-kit', 'name': 'Context Engineering Kit', 'license': 'GPL-3.0', 'domain': 'agent-skills', 'summary': 'Hand-crafted Claude Code Skills focused on improving agent results quality. Compatible with OpenCode, Cursor, Antigravity, Gemini CLI, and others. Includes CodeRabbit open-source… — agent-skill manifest checks, trigger planning and context budget.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'GNU General Public License v3.0', 'link_status': 'ok', 'user_num': 342, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/NeoLabHQ/context-engineering-kit', 'stars': 1904, 'language': 'TypeScript', 'size_kb': 10745, 'default_branch': 'master', 'pushed_at': '2026-12-12T23:28:48Z', 'archived': False, 'w2': True, 'num': 10667}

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


def is_neolabhq_context_engineering_kit_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def neolabhq_context_engineering_kit_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def neolabhq_context_engineering_kit_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def neolabhq_context_engineering_kit_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def neolabhq_context_engineering_kit_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_neolabhq_context_engineering_kit_available", "neolabhq_context_engineering_kit_get_info",
    "neolabhq_context_engineering_kit_memory_add", "neolabhq_context_engineering_kit_memory_search", "neolabhq_context_engineering_kit_run",
]
