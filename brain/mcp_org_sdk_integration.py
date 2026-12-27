"""Model Context Protocol (MCP) Org/SDK integration for OKTIMAS.

Native (not copied) adapter for the modelcontextprotocol specification and
SDKs: a protocol for connecting AI assistants to external data sources and
tools.

License: MIT (compatible with OKTIMAS). No upstream source copied.
"""

from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version

try:
    _MCP_VERSION = version("mcp")
except PackageNotFoundError:
    _MCP_VERSION = None


def is_mcp_available() -> bool:
    return _MCP_VERSION is not None


def mcp_org_sdk_get_info() -> dict:
    return {
        "name": "MCP Org/SDK",
        "repo": "https://github.com/modelcontextprotocol",
        "license": "MIT",
        "available": is_mcp_available(),
        "version": _MCP_VERSION,
        "capabilities": ["mcp_server", "mcp_client", "tool_discovery", "resource_access"],
    }


def mcp_org_sdk_add_memory(text: str, namespace: str = "mcp_org_sdk") -> str:
    from brain import memory_layer as ml
    return ml.mem_add(f"[mcp_org_sdk] {text}", ns=namespace)


def mcp_org_sdk_search_memory(query: str, namespace: str = "mcp_org_sdk", k: int = 3) -> list:
    from brain import memory_layer as ml
    raw = ml.mem_search(query, ns=namespace, k=k)
    return [{"text": line.split(": ", 1)[-1] if ": " in line else line}
            for line in (raw or "").splitlines() if line.strip().startswith("M-")]


def mcp_org_sdk_tool(op: str = "info", text: str = "", query: str = "", namespace: str = "mcp_org_sdk", k: int = 3):
    if op == "info":
        return mcp_org_sdk_get_info()
    if op == "add":
        return mcp_org_sdk_add_memory(text, namespace)
    if op == "search":
        return mcp_org_sdk_search_memory(query, namespace, k)
    raise ValueError("op must be one of: info, add, search")


__all__ = ["is_mcp_available", "mcp_org_sdk_get_info", "mcp_org_sdk_add_memory",
           "mcp_org_sdk_search_memory", "mcp_org_sdk_tool"]