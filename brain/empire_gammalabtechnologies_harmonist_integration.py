"""Harmonist integration for OKTIMAS (179 · GammaLabTechnologies/harmonist) — multi-agent.

Upstream : https://github.com/GammaLabTechnologies/harmonist
License  : MIT
Tier     : native-offline
Ops      : demo | role_plan | debate_round | consensus_check | turn_budget

What OKTIMAS does with it: Portable AI agent orchestration with mechanical protocol enforcement. 186 agents, zero runtime dependencies. — role plans, debate rounds and consensus checks.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'GammaLabTechnologies/harmonist', 'name': 'Harmonist', 'license': 'MIT', 'domain': 'multi-agent', 'summary': 'Portable AI agent orchestration with mechanical protocol enforcement. 186 agents, zero runtime dependencies. — role plans, debate rounds and consensus checks.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 179, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/GammaLabTechnologies/harmonist', 'stars': 2091, 'language': 'Python', 'size_kb': 2180, 'default_branch': 'main', 'pushed_at': '2026-06-09T23:15:07Z', 'archived': False, 'w2': True, 'num': 10512}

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


def is_gammalabtechnologies_harmonist_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def gammalabtechnologies_harmonist_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def gammalabtechnologies_harmonist_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def gammalabtechnologies_harmonist_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def gammalabtechnologies_harmonist_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_gammalabtechnologies_harmonist_available", "gammalabtechnologies_harmonist_get_info",
    "gammalabtechnologies_harmonist_memory_add", "gammalabtechnologies_harmonist_memory_search", "gammalabtechnologies_harmonist_run",
]
