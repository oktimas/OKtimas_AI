"""MemGPT integration for OKTIMAS (21/9353) — agent-sdk.

Upstream : https://github.com/cpacker/MemGPT
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | agent_spec | tool_schema | handoff_plan | agent_cost_plan

What OKTIMAS does with it: Long-term-memory agent framework with tiered memory (now Letta).

Registry-level adapter: the ops below run OKTIMAS' shared native engines in
this repo's namespace.  Upstream code is NOT ported or redistributed, so the
only obligation is the attribution above.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'cpacker/MemGPT', 'name': 'MemGPT', 'license': 'Apache-2.0', 'domain': 'agent-sdk', 'summary': 'Long-term-memory agent framework with tiered memory (now Letta).', 'extra_ops': [], 'license_verified': True, 'license_detail': 'Apache License 2.0', 'link_status': 'ok', 'user_num': 21, 'list_id': '650v11', 'source': 'curated batch 650v11', 'num': 2643, 'url': 'https://github.com/cpacker/MemGPT'}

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
    "github_full_name": SPEC.get("github_full_name", ""),
    "github_stars": SPEC.get("github_stars", 0),
    "github_language": SPEC.get("github_language", ""),
}


def is_cpacker_memgpt_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def cpacker_memgpt_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def cpacker_memgpt_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def cpacker_memgpt_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def cpacker_memgpt_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_cpacker_memgpt_available",
    "cpacker_memgpt_get_info",
    "cpacker_memgpt_memory_add",
    "cpacker_memgpt_memory_search",
    "cpacker_memgpt_run",
]
