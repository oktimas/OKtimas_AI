"""Dsh Memory integration for OKTIMAS (3834/550) — memory.

Upstream : https://github.com/FuRongJun-1999/dsh-memory
License  : MIT
Tier     : native-offline
Ops      : demo | rank | chunk | temporal | compress

What OKTIMAS does with it: 灵枢 LINGSHU · 为 AI Agent 提供可追溯、可复核的本地长期记忆，建立可信的自我。以 Markdown 保存记忆，支持分层写入复核与带证据的召回，适配 DeepSeek Harness 和其他 MCP 宿主。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3834, 'slug': 'FuRongJun-1999/dsh-memory', 'name': 'Dsh Memory', 'license': 'MIT', 'domain': 'memory', 'summary': '灵枢 LINGSHU · 为 AI Agent 提供可追溯、可复核的本地长期记忆，建立可信的自我。以 Markdown 保存记忆，支持分层写入复核与带证据的召回，适配 DeepSeek Harness 和其他 MCP 宿主。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_furongjun_1999_dsh_memory_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def furongjun_1999_dsh_memory_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def furongjun_1999_dsh_memory_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def furongjun_1999_dsh_memory_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def furongjun_1999_dsh_memory_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_furongjun_1999_dsh_memory_available",
    "furongjun_1999_dsh_memory_get_info",
    "furongjun_1999_dsh_memory_memory_add",
    "furongjun_1999_dsh_memory_memory_search",
    "furongjun_1999_dsh_memory_run",
]
