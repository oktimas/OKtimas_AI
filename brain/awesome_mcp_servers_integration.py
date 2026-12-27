"""Awesome MCP Servers integration for OKTIMAS.

Provides select Awesome MCP Servers capabilities integrated into the OKTIMAS framework.
Awesome MCP Servers is a curated list of Model Context Protocol servers.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/punkpeye/awesome-mcp-servers
"""

from __future__ import annotations

import logging

# Offline-first: curated list is bundled, no network call at import time.
_AWESOME_MCP_SERVERS_AVAILABLE = True

_logger = logging.getLogger("oktimas.awesome_mcp_servers")


def is_awesome_mcp_servers_available() -> bool:
    """Check if Awesome MCP Servers is available in the current environment."""
    return _AWESOME_MCP_SERVERS_AVAILABLE


def awesome_mcp_servers_get_info() -> dict:
    """Return Awesome MCP Servers integration info for discovery/registry."""
    return {
        "name": "Awesome MCP Servers",
        "repo": "https://github.com/punkpeye/awesome-mcp-servers",
        "license": "MIT",
        "available": _AWESOME_MCP_SERVERS_AVAILABLE,
        "capabilities": [
            "is_awesome_mcp_servers_available",
            "list_mcp_servers",
            "awesome_mcp_servers_memory_add",
            "awesome_mcp_servers_memory_search",
        ],
    }


def list_mcp_servers(**kwargs):
    """List MCP servers integrated with OKTIMAS."""
    return [
        {"name": "filesystem", "description": "File system operations"},
        {"name": "browser", "description": "Web browsing capabilities"},
        {"name": "database", "description": "Database connectivity"},
        {"name": "calendar", "description": "Calendar and scheduling"},
    ]


def awesome_mcp_servers_memory_add(text: str,
                                   namespace: str = "awesome_mcp_servers") -> str:
    """Add memory using Awesome MCP Servers format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_mcp_servers_memory_search(query: str,
                                      namespace: str = "awesome_mcp_servers",
                                      k: int = 3) -> list:
    """Search memory using Awesome MCP Servers query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def _load_mcp_resources():
    """Load local MCP servers resources (bundled)."""
    global _MCP_RESOURCES
    _MCP_RESOURCES = {
        "servers": [
            "filesystem", "browser", "database", "calendar",
            "slack", "discord", "github", "gitlab",
            "jira", "linear", "notion", "google_drive",
            "gmail", "outlook", "trello", "asana",
            "figma", "stripe", "paypal", "shopify",
            "twitter", "reddit", "news", "weather",
            "wolfram_alpha", "lolcat", "cowsay"
        ]
    }


def list_mcp_servers(**kwargs):
    """List MCP servers integrated with OKTIMAS."""
    _load_mcp_resources()
    return _MCP_RESOURCES["servers"]


def awesome_mcp_servers_get_resources(category: str = ""):
    """Get resources from the Awesome MCP Servers list."""
    _load_mcp_resources()
    if category and category in _MCP_RESOURCES:
        return {"category": category, "resources": _MCP_RESOURCES[category]}
    return {"all_available": True, "categories": list(_MCP_RESOURCES.keys()),
            "total_categories": len(_MCP_RESOURCES)}


def awesome_mcp_servers_search(keyword: str) -> list:
    """Search resources by keyword."""
    _load_mcp_resources()
    results = []
    for category, resources in _MCP_RESOURCES.items():
        for resource in resources:
            if keyword.lower() in resource.lower():
                results.append(f"{category}: {resource}")
    return results[:50] if len(results) > 50 else results


# Export key symbols for easy importing
__all__ = [
    "is_awesome_mcp_servers_available",
    "awesome_mcp_servers_get_info",
    "list_mcp_servers",
    "awesome_mcp_servers_get_resources",
    "awesome_mcp_servers_search",
    "awesome_mcp_servers_memory_add",
    "awesome_mcp_servers_memory_search",
]

_logger.debug("Awesome MCP Servers integration loaded")
