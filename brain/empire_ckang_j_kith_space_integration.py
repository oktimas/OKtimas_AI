"""Kith Space integration for OKTIMAS (5909/550) — agent-society.

Upstream : https://github.com/CKang-J/Kith-space
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | plan | score | vote | episode_stats

What OKTIMAS does with it: 面向个人的本地多 Agent 协同工作空间。与拥有独立身份与持久记忆的 AI 队友深度协作：频道分工、任务指派、无限矢量画布与原生 MCP。A local-first multi-agent collaborative workspace.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5909, 'slug': 'CKang-J/Kith-space', 'name': 'Kith Space', 'license': 'Apache-2.0', 'domain': 'agent-society', 'summary': '面向个人的本地多 Agent 协同工作空间。与拥有独立身份与持久记忆的 AI 队友深度协作：频道分工、任务指派、无限矢量画布与原生 MCP。A local-first multi-agent collaborative workspace.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_ckang_j_kith_space_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ckang_j_kith_space_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ckang_j_kith_space_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ckang_j_kith_space_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ckang_j_kith_space_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ckang_j_kith_space_available",
    "ckang_j_kith_space_get_info",
    "ckang_j_kith_space_memory_add",
    "ckang_j_kith_space_memory_search",
    "ckang_j_kith_space_run",
]
