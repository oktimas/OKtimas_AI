"""fastapi_mcp integration for OKTIMAS.

fastapi_mcp (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tadata-org/fastapi_mcp

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TADATA_ORG_FASTAPI_MCP_URL',)
_TADATA_ORG_FASTAPI_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TADATA_ORG_FASTAPI_MCP_ENDPOINT = _val
        break
_TADATA_ORG_FASTAPI_MCP_AVAILABLE = bool(_TADATA_ORG_FASTAPI_MCP_ENDPOINT)
_TADATA_ORG_FASTAPI_MCP_IMPORT_ERROR = None if _TADATA_ORG_FASTAPI_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the fastapi_mcp adapter"
)


_logger = logging.getLogger("oktimas.tadata_org_fastapi_mcp")


def is_tadata_org_fastapi_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TADATA_ORG_FASTAPI_MCP_AVAILABLE


def tadata_org_fastapi_mcp_memory_add(text: str, namespace: str = "tadata_org_fastapi_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the fastapi_mcp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tadata_org_fastapi_mcp_memory_search(query: str, namespace: str = "tadata_org_fastapi_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for fastapi_mcp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tadata_org_fastapi_mcp_get_info() -> dict:
    """Return fastapi_mcp integration info for discovery/registry."""
    return {
        "name": "fastapi_mcp",
        "repo": "https://github.com/tadata-org/fastapi_mcp",
        "license": "MIT",
        "kind": "adapter",
        "available": _TADATA_ORG_FASTAPI_MCP_AVAILABLE,
        "load_error": _TADATA_ORG_FASTAPI_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tadata_org_fastapi_mcp_available",
            "tadata_org_fastapi_mcp_memory_add",
            "tadata_org_fastapi_mcp_memory_search",
        ],
    }


__all__ = [
    "is_tadata_org_fastapi_mcp_available",
    "tadata_org_fastapi_mcp_memory_add",
    "tadata_org_fastapi_mcp_memory_search",
    "tadata_org_fastapi_mcp_get_info",
]

if _TADATA_ORG_FASTAPI_MCP_AVAILABLE:
    _logger.info("fastapi_mcp adapter configured")
else:
    _logger.debug("fastapi_mcp adapter not configured")
