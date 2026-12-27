"""Agent R1 integration for OKTIMAS (475 · AgentR1/Agent-R1) — post-training-rl.

Upstream : https://github.com/AgentR1/Agent-R1
License  : MIT
Tier     : native-offline
Ops      : demo | config_review | train_plan | loss | dataset_audit | grpo

What OKTIMAS does with it: Agent-R1: Training Powerful LLM Agents with End-to-End Reinforcement Learning — config review, training plans and loss checks.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'AgentR1/Agent-R1', 'name': 'Agent R1', 'license': 'MIT', 'domain': 'post-training-rl', 'summary': 'Agent-R1: Training Powerful LLM Agents with End-to-End Reinforcement Learning — config review, training plans and loss checks.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 475, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/AgentR1/Agent-R1', 'stars': 1734, 'language': 'Python', 'size_kb': 8210, 'default_branch': 'main', 'pushed_at': '2026-12-14T18:27:09Z', 'archived': False, 'w2': True, 'num': 10796}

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


def is_agentr1_agent_r1_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def agentr1_agent_r1_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def agentr1_agent_r1_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def agentr1_agent_r1_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def agentr1_agent_r1_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_agentr1_agent_r1_available", "agentr1_agent_r1_get_info",
    "agentr1_agent_r1_memory_add", "agentr1_agent_r1_memory_search", "agentr1_agent_r1_run",
]
