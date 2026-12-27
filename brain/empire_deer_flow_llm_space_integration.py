"""LLM Space integration for OKTIMAS (95 · deer-flow/llm-space) — agent-harness.

Upstream : https://github.com/deer-flow/llm-space
License  : MIT
Tier     : native-offline
Ops      : demo | context_budget_plan | patch_plan | repo_map | agent_cost_plan

What OKTIMAS does with it: A desktop app to prototype agent ideas, inspect every harness step, replay failures, and evaluate performance, all in one place. Local-first, cloud-ready for managed agents. — context budgets, repo maps and patch plans.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'deer-flow/llm-space', 'name': 'LLM Space', 'license': 'MIT', 'domain': 'agent-harness', 'summary': 'A desktop app to prototype agent ideas, inspect every harness step, replay failures, and evaluate performance, all in one place. Local-first, cloud-ready for managed agents. — context budgets, repo maps and patch plans.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 95, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/deer-flow/llm-space', 'stars': 2209, 'language': 'TypeScript', 'size_kb': 43906, 'default_branch': 'main', 'pushed_at': '2026-11-09T08:51:52Z', 'archived': False, 'w2': True, 'num': 10436}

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


def is_deer_flow_llm_space_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def deer_flow_llm_space_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def deer_flow_llm_space_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def deer_flow_llm_space_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def deer_flow_llm_space_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_deer_flow_llm_space_available", "deer_flow_llm_space_get_info",
    "deer_flow_llm_space_memory_add", "deer_flow_llm_space_memory_search", "deer_flow_llm_space_run",
]
