"""Hivedock integration for OKTIMAS (3614/550) — memory.

Upstream : https://github.com/Zafer-Liu/hivedock
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | rank | chunk | temporal | compress

What OKTIMAS does with it: HiveDock — One shared brain & loadout for all your AI coding agents. Sync Memory, Skills & MCP across 11+ clients locally. | 终结多 Agent 失忆与重复配置：统一管理记忆、Skills 与 MCP 的本地桌面应用。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3614, 'slug': 'Zafer-Liu/hivedock', 'name': 'Hivedock', 'license': 'Apache-2.0', 'domain': 'memory', 'summary': 'HiveDock — One shared brain & loadout for all your AI coding agents. Sync Memory, Skills & MCP across 11+ clients locally. | 终结多 Agent 失忆与重复配置：统一管理记忆、Skills 与 MCP 的本地桌面应用。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_zafer_liu_hivedock_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def zafer_liu_hivedock_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def zafer_liu_hivedock_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def zafer_liu_hivedock_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def zafer_liu_hivedock_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_zafer_liu_hivedock_available",
    "zafer_liu_hivedock_get_info",
    "zafer_liu_hivedock_memory_add",
    "zafer_liu_hivedock_memory_search",
    "zafer_liu_hivedock_run",
]
