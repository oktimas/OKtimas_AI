"""Best Of Agent Harnesses integration for OKTIMAS (459 · RyanAlberts/best-of-Agent-Harnesses) — catalog-registry.

Upstream : https://github.com/RyanAlberts/best-of-Agent-Harnesses
License  : CC-BY-SA-4.0
Tier     : native-offline
Ops      : demo | catalog_search | catalog_entry | catalog_audit

What OKTIMAS does with it: Ranked list of 187 AI agent harnesses, plus templates, playbooks, MCP, and learning resources. Rescored weekly. — catalog search, entry lookup and corpus audit.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'RyanAlberts/best-of-Agent-Harnesses', 'name': 'Best Of Agent Harnesses', 'license': 'CC-BY-SA-4.0', 'domain': 'catalog-registry', 'summary': 'Ranked list of 187 AI agent harnesses, plus templates, playbooks, MCP, and learning resources. Rescored weekly. — catalog search, entry lookup and corpus audit.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'Creative Commons Attribution Share Alike 4.0 International', 'link_status': 'ok', 'user_num': 459, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/RyanAlberts/best-of-Agent-Harnesses', 'stars': 1780, 'language': 'Python', 'size_kb': 5753, 'default_branch': 'main', 'pushed_at': '2026-12-19T15:10:34Z', 'archived': False, 'w2': True, 'num': 10780}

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


def is_ryanalberts_best_of_agent_harnesses_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ryanalberts_best_of_agent_harnesses_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ryanalberts_best_of_agent_harnesses_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ryanalberts_best_of_agent_harnesses_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ryanalberts_best_of_agent_harnesses_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_ryanalberts_best_of_agent_harnesses_available", "ryanalberts_best_of_agent_harnesses_get_info",
    "ryanalberts_best_of_agent_harnesses_memory_add", "ryanalberts_best_of_agent_harnesses_memory_search", "ryanalberts_best_of_agent_harnesses_run",
]
