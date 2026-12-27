"""XPack MCP Marketplace integration for OKTIMAS (6437/550) — long-context.

Upstream : https://github.com/xpack-ai/XPack-MCP-Marketplace
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | long_context_probe | chunk | compress

What OKTIMAS does with it: The world’s first open-source MCP monetization platform, to quickly create and sell your own MCP server in just minutes. | XPack 是全球首个开源 MCP 交易平台，帮助你在10分钟内快速搭建自己的 MCP 商店并立刻开始销售 MCP 服务。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6437, 'slug': 'xpack-ai/XPack-MCP-Marketplace', 'name': 'XPack MCP Marketplace', 'license': 'Apache-2.0', 'domain': 'long-context', 'summary': 'The world’s first open-source MCP monetization platform, to quickly create and sell your own MCP server in just minutes. | XPack 是全球首个开源 MCP 交易平台，帮助你在10分钟内快速搭建自己的 MCP 商店并立刻开始销售 MCP 服务。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_xpack_ai_xpack_mcp_marketplace_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def xpack_ai_xpack_mcp_marketplace_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def xpack_ai_xpack_mcp_marketplace_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def xpack_ai_xpack_mcp_marketplace_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def xpack_ai_xpack_mcp_marketplace_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_xpack_ai_xpack_mcp_marketplace_available",
    "xpack_ai_xpack_mcp_marketplace_get_info",
    "xpack_ai_xpack_mcp_marketplace_memory_add",
    "xpack_ai_xpack_mcp_marketplace_memory_search",
    "xpack_ai_xpack_mcp_marketplace_run",
]
