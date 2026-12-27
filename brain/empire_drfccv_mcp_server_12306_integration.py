"""MCP Server 12306 integration for OKTIMAS (3611/550) — agent-architecture.

Upstream : https://github.com/drfccv/mcp-server-12306
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: 12306 MCP Server​​ 是一个基于 ​​Model Context Protocol (MCP)​​ 的高性能火车票查询后端系统。它通过标准化接口提供官方 12306 的实时数据服务，包括余票查询、车站信息、列车经停站、中转换乘方案等核心功能。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3611, 'slug': 'drfccv/mcp-server-12306', 'name': 'MCP Server 12306', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': '12306 MCP Server\u200b\u200b 是一个基于 \u200b\u200bModel Context Protocol (MCP)\u200b\u200b 的高性能火车票查询后端系统。它通过标准化接口提供官方 12306 的实时数据服务，包括余票查询、车站信息、列车经停站、中转换乘方案等核心功能。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_drfccv_mcp_server_12306_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def drfccv_mcp_server_12306_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def drfccv_mcp_server_12306_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def drfccv_mcp_server_12306_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def drfccv_mcp_server_12306_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_drfccv_mcp_server_12306_available",
    "drfccv_mcp_server_12306_get_info",
    "drfccv_mcp_server_12306_memory_add",
    "drfccv_mcp_server_12306_memory_search",
    "drfccv_mcp_server_12306_run",
]
