"""Codexpro integration for OKTIMAS (173 · rebel0789/codexpro) — agent-harness.

Upstream : https://github.com/rebel0789/codexpro
License  : MIT
Tier     : native-offline
Ops      : demo | context_budget_plan | patch_plan | repo_map | agent_cost_plan

What OKTIMAS does with it: Use ChatGPT Developer Mode as a local coding agent for your repo through MCP. — context budgets, repo maps and patch plans.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'rebel0789/codexpro', 'name': 'Codexpro', 'license': 'MIT', 'domain': 'agent-harness', 'summary': 'Use ChatGPT Developer Mode as a local coding agent for your repo through MCP. — context budgets, repo maps and patch plans.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 173, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/rebel0789/codexpro', 'stars': 2100, 'language': 'JavaScript', 'size_kb': 2573, 'default_branch': 'main', 'pushed_at': '2026-10-01T07:35:55Z', 'archived': False, 'w2': True, 'num': 10506}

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


def is_rebel0789_codexpro_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def rebel0789_codexpro_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def rebel0789_codexpro_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def rebel0789_codexpro_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def rebel0789_codexpro_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_rebel0789_codexpro_available", "rebel0789_codexpro_get_info",
    "rebel0789_codexpro_memory_add", "rebel0789_codexpro_memory_search", "rebel0789_codexpro_run",
]
