"""LLMStack integration for OKTIMAS (26 · trypromptly/LLMStack) — agent-sdk.

Upstream : https://github.com/trypromptly/LLMStack
License  : NOASSERTION (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | agent_spec | tool_schema | handoff_plan | agent_cost_plan

What OKTIMAS does with it: No-code multi-agent framework to build LLM Agents, workflows and applications with your data — agent spec, tool schema and handoff planning.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'trypromptly/LLMStack', 'name': 'LLMStack', 'license': 'NOASSERTION', 'domain': 'agent-sdk', 'summary': 'No-code multi-agent framework to build LLM Agents, workflows and applications with your data — agent spec, tool schema and handoff planning.', 'extra_ops': [], 'license_verified': False, 'license_detail': '**Acceptance**', 'link_status': 'ok', 'user_num': 26, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/trypromptly/LLMStack', 'stars': 2305, 'language': 'Python', 'size_kb': 108502, 'default_branch': 'main', 'pushed_at': '2024-12-11T19:59:51Z', 'archived': False, 'w2': True, 'num': 10374}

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


def is_trypromptly_llmstack_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def trypromptly_llmstack_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def trypromptly_llmstack_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def trypromptly_llmstack_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def trypromptly_llmstack_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_trypromptly_llmstack_available", "trypromptly_llmstack_get_info",
    "trypromptly_llmstack_memory_add", "trypromptly_llmstack_memory_search", "trypromptly_llmstack_run",
]
