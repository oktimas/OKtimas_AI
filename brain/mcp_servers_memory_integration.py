"""MCP Servers (Memory) integration for OKTIMAS.

Native (not copied) adapter for the modelcontextprotocol/servers memory
server: a reference MCP server providing persistent memory tools.

License: MIT (compatible with OKTIMAS). No upstream source copied.
"""

from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version

try:
    _MCP_SERVERS_VERSION = version("mcp-servers")
except PackageNotFoundError:
    _MCP_SERVERS_VERSION = None


def is_mcp_servers_memory_available() -> bool:
    return _MCP_SERVERS_VERSION is not None


def mcp_servers_memory_get_info() -> dict:
    return {
        "name": "MCP Servers (Memory)",
        "repo": "https://github.com/modelcontextprotocol/servers",
        "license": "MIT",
        "available": is_mcp_servers_memory_available(),
        "version": _MCP_SERVERS_VERSION,
        "capabilities": ["memory_store", "memory_retrieve", "memory_search", "memory_delete"],
    }


def mcp_servers_memory_add_memory(text: str, namespace: str = "mcp_servers_memory") -> str:
    from brain import memory_layer as ml
    return ml.mem_add(f"[mcp_servers_memory] {text}", ns=namespace)


def mcp_servers_memory_search_memory(query: str, namespace: str = "mcp_servers_memory", k: int = 3) -> list:
    from brain import memory_layer as ml
    raw = ml.mem_search(query, ns=namespace, k=k)
    return [{"text": line.split(": ", 1)[-1] if ": " in line else line}
            for line in (raw or "").splitlines() if line.strip().startswith("M-")]


def mcp_servers_memory_tool(op: str = "info", text: str = "", query: str = "", namespace: str = "mcp_servers_memory", k: int = 3):
    if op == "info":
        return mcp_servers_memory_get_info()
    if op == "add":
        return mcp_servers_memory_add_memory(text, namespace)
    if op == "search":
        return mcp_servers_memory_search_memory(query, namespace, k)
    raise ValueError("op must be one of: info, add, search")


__all__ = ["is_mcp_servers_memory_available", "mcp_servers_memory_get_info", "mcp_servers_memory_add_memory",
           "mcp_servers_memory_search_memory", "mcp_servers_memory_tool"]