"""OpenHands integration for OKTIMAS (20/61) — agent-harness.

Upstream : https://github.com/All-Hands-AI/OpenHands
License  : MIT
Tier     : native-offline
Ops      : demo | context_budget_plan | patch_plan | repo_map | agent_cost_plan

What OKTIMAS does with it: OpenHands (All-Hands-AI) — coding-agent harness plans, context budgets and patch plans.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine module; no upstream source is
copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'All-Hands-AI/OpenHands', 'name': 'OpenHands', 'license': 'MIT', 'domain': 'agent-harness', 'summary': 'OpenHands (All-Hands-AI) — coding-agent harness plans, context budgets and patch plans.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 20, 'list_id': '168', 'source': 'user list 168 (2026-12-16)', 'flag': '', 'num': 6694, 'url': 'https://github.com/All-Hands-AI/OpenHands'}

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
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_all_hands_ai_openhands_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def all_hands_ai_openhands_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def all_hands_ai_openhands_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def all_hands_ai_openhands_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def all_hands_ai_openhands_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_all_hands_ai_openhands_available", "all_hands_ai_openhands_get_info",
    "all_hands_ai_openhands_memory_add", "all_hands_ai_openhands_memory_search", "all_hands_ai_openhands_run",
]
