"""Drupal Dev MCP integration for OKTIMAS.

Drupal Dev MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ednark/drupal-dev-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DRUPAL_DEV_MCP_URL',)
_DRUPAL_DEV_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DRUPAL_DEV_MCP_ENDPOINT = _val
        break
_DRUPAL_DEV_MCP_AVAILABLE = bool(_DRUPAL_DEV_MCP_ENDPOINT)
_DRUPAL_DEV_MCP_IMPORT_ERROR = None if _DRUPAL_DEV_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Drupal Dev MCP adapter"
)


_logger = logging.getLogger("oktimas.drupal_dev_mcp")


def is_drupal_dev_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DRUPAL_DEV_MCP_AVAILABLE


def drupal_dev_mcp_memory_add(text: str, namespace: str = "drupal_dev_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Drupal Dev MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def drupal_dev_mcp_memory_search(query: str, namespace: str = "drupal_dev_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Drupal Dev MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def drupal_dev_mcp_get_info() -> dict:
    """Return Drupal Dev MCP integration info for discovery/registry."""
    return {
        "name": "Drupal Dev MCP",
        "repo": "https://github.com/ednark/drupal-dev-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _DRUPAL_DEV_MCP_AVAILABLE,
        "load_error": _DRUPAL_DEV_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_drupal_dev_mcp_available",
            "drupal_dev_mcp_memory_add",
            "drupal_dev_mcp_memory_search",
        ],
    }


__all__ = [
    "is_drupal_dev_mcp_available",
    "drupal_dev_mcp_memory_add",
    "drupal_dev_mcp_memory_search",
    "drupal_dev_mcp_get_info",
]

if _DRUPAL_DEV_MCP_AVAILABLE:
    _logger.info("Drupal Dev MCP adapter configured")
else:
    _logger.debug("Drupal Dev MCP adapter not configured")
