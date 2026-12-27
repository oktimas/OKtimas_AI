"""AWS MCP Servers integration for OKTIMAS.

AWS MCP Servers (Apache-2.0) [B38] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/awslabs/mcp

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AWS_MCP_DIR',)
_AWS_MCP_SERVERS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWS_MCP_SERVERS_ENDPOINT = _val
        break
_AWS_MCP_SERVERS_AVAILABLE = bool(_AWS_MCP_SERVERS_ENDPOINT)
_AWS_MCP_SERVERS_IMPORT_ERROR = None if _AWS_MCP_SERVERS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AWS MCP Servers adapter"
)


_logger = logging.getLogger("oktimas.aws_mcp_servers")


def is_aws_mcp_servers_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWS_MCP_SERVERS_AVAILABLE


def aws_mcp_servers_memory_add(text: str, namespace: str = "aws_mcp_servers") -> str:
    """Store a note in the OKTIMAS memory layer under the AWS MCP Servers namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aws_mcp_servers_memory_search(query: str, namespace: str = "aws_mcp_servers", k: int = 3) -> list:
    """Search OKTIMAS memory for AWS MCP Servers notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aws_mcp_servers_get_info() -> dict:
    """Return AWS MCP Servers integration info for discovery/registry."""
    return {
        "name": "AWS MCP Servers",
        "repo": "https://github.com/awslabs/mcp",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _AWS_MCP_SERVERS_AVAILABLE,
        "load_error": _AWS_MCP_SERVERS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_aws_mcp_servers_available",
            "aws_mcp_servers_memory_add",
            "aws_mcp_servers_memory_search",
        ],
    }


__all__ = [
    "is_aws_mcp_servers_available",
    "aws_mcp_servers_memory_add",
    "aws_mcp_servers_memory_search",
    "aws_mcp_servers_get_info",
]

if _AWS_MCP_SERVERS_AVAILABLE:
    _logger.info("AWS MCP Servers adapter configured")
else:
    _logger.debug("AWS MCP Servers adapter not configured")
