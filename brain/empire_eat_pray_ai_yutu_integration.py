"""Yutu integration for OKTIMAS (4035/550) — prompt-optimization.

Upstream : https://github.com/eat-pray-ai/yutu
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: CLI, MCP server, and AI agent to automate YouTube workflows.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4035, 'slug': 'eat-pray-ai/yutu', 'name': 'Yutu', 'license': 'Apache-2.0', 'domain': 'prompt-optimization', 'summary': 'CLI, MCP server, and AI agent to automate YouTube workflows.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": "https://github.com/" + SLUG,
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
}


def is_eat_pray_ai_yutu_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def eat_pray_ai_yutu_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def eat_pray_ai_yutu_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def eat_pray_ai_yutu_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def eat_pray_ai_yutu_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_eat_pray_ai_yutu_available",
    "eat_pray_ai_yutu_get_info",
    "eat_pray_ai_yutu_memory_add",
    "eat_pray_ai_yutu_memory_search",
    "eat_pray_ai_yutu_run",
]
