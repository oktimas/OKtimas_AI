"""Skales integration for OKTIMAS (69 · skalesapp/skales) — agent-harness.

Upstream : https://github.com/skalesapp/skales
License  : NOASSERTION (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | context_budget_plan | patch_plan | repo_map | agent_cost_plan

What OKTIMAS does with it: Personal AI agent harness for macOS, Windows, Linux, Android & iOS. New: Skales Scout, lasting AI agents that keep working on your desk, each optionally in its own virtual machine. Chat,… — context budgets, repo maps and patch plans.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'skalesapp/skales', 'name': 'Skales', 'license': 'NOASSERTION', 'domain': 'agent-harness', 'summary': 'Personal AI agent harness for macOS, Windows, Linux, Android & iOS. New: Skales Scout, lasting AI agents that keep working on your desk, each optionally in its own virtual machine. Chat,… — context budgets, repo maps and patch plans.', 'extra_ops': [], 'license_verified': False, 'license_detail': 'Skales End User Licence Agreement', 'link_status': 'ok', 'user_num': 69, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/skalesapp/skales', 'stars': 2255, 'language': '', 'size_kb': 11654, 'default_branch': 'main', 'pushed_at': '2026-11-24T20:47:06Z', 'archived': False, 'w2': True, 'num': 10413}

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


def is_skalesapp_skales_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def skalesapp_skales_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def skalesapp_skales_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def skalesapp_skales_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def skalesapp_skales_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_skalesapp_skales_available", "skalesapp_skales_get_info",
    "skalesapp_skales_memory_add", "skalesapp_skales_memory_search", "skalesapp_skales_run",
]
