"""Spec Kitty integration for OKTIMAS (428 · open-kitty/spec-kitty) — agent-workflow.

Upstream : https://github.com/open-kitty/spec-kitty
License  : MIT
Tier     : native-offline
Ops      : demo | spec_plan | acceptance_check | iteration_plan | agent_cost_plan

What OKTIMAS does with it: Open-source CLI for spec-driven development with AI coding agents. Keeps specs, plans, work packages, reviews and merge decisions in your Git repository and runs agents in parallel in… — spec plans, acceptance checks and iteration budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'open-kitty/spec-kitty', 'name': 'Spec Kitty', 'license': 'MIT', 'domain': 'agent-workflow', 'summary': 'Open-source CLI for spec-driven development with AI coding agents. Keeps specs, plans, work packages, reviews and merge decisions in your Git repository and runs agents in parallel in… — spec plans, acceptance checks and iteration budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 428, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/open-kitty/spec-kitty', 'stars': 1790, 'language': 'Python', 'size_kb': 339914, 'default_branch': 'main', 'pushed_at': '2026-12-20T13:22:06Z', 'archived': False, 'w2': True, 'num': 10749}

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


def is_open_kitty_spec_kitty_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def open_kitty_spec_kitty_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def open_kitty_spec_kitty_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def open_kitty_spec_kitty_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def open_kitty_spec_kitty_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_open_kitty_spec_kitty_available", "open_kitty_spec_kitty_get_info",
    "open_kitty_spec_kitty_memory_add", "open_kitty_spec_kitty_memory_search", "open_kitty_spec_kitty_run",
]
