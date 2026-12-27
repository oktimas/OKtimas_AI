"""OpenMonoAgent AI integration for OKTIMAS (271 · StartupHakk/OpenMonoAgent.ai) — agent-harness.

Upstream : https://github.com/StartupHakk/OpenMonoAgent.ai
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | context_budget_plan | patch_plan | repo_map | agent_cost_plan

What OKTIMAS does with it: (BETA) AI shouldn't have a meter. Unlimited tokens. Forever. Your machine. Your agent. Use it from anywhere. Terminal-native coding agent powered by local LLMs — 100% open source, free… — context budgets, repo maps and patch plans.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'StartupHakk/OpenMonoAgent.ai', 'name': 'OpenMonoAgent AI', 'license': 'AGPL-3.0', 'domain': 'agent-harness', 'summary': "(BETA) AI shouldn't have a meter. Unlimited tokens. Forever. Your machine. Your agent. Use it from anywhere. Terminal-native coding agent powered by local LLMs — 100% open source, free… — context budgets, repo maps and patch plans.", 'extra_ops': [], 'license_verified': True, 'license_detail': 'GNU Affero GPL v3', 'link_status': 'ok', 'user_num': 271, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/StartupHakk/OpenMonoAgent.ai', 'stars': 1958, 'language': 'C#', 'size_kb': 15708, 'default_branch': 'main', 'pushed_at': '2026-12-18T15:32:31Z', 'archived': False, 'w2': True, 'num': 10601}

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


def is_startuphakk_openmonoagent_ai_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def startuphakk_openmonoagent_ai_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def startuphakk_openmonoagent_ai_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def startuphakk_openmonoagent_ai_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def startuphakk_openmonoagent_ai_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_startuphakk_openmonoagent_ai_available", "startuphakk_openmonoagent_ai_get_info",
    "startuphakk_openmonoagent_ai_memory_add", "startuphakk_openmonoagent_ai_memory_search", "startuphakk_openmonoagent_ai_run",
]
