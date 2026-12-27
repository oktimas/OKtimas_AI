"""fastmcp integration for OKTIMAS.

fastmcp (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/prefecthq/fastmcp

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PREFECTHQ_FASTMCP_URL',)
_PREFECTHQ_FASTMCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PREFECTHQ_FASTMCP_ENDPOINT = _val
        break
_PREFECTHQ_FASTMCP_AVAILABLE = bool(_PREFECTHQ_FASTMCP_ENDPOINT)
_PREFECTHQ_FASTMCP_IMPORT_ERROR = None if _PREFECTHQ_FASTMCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the fastmcp adapter"
)


_logger = logging.getLogger("oktimas.prefecthq_fastmcp")


def is_prefecthq_fastmcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PREFECTHQ_FASTMCP_AVAILABLE


def prefecthq_fastmcp_memory_add(text: str, namespace: str = "prefecthq_fastmcp") -> str:
    """Store a note in the OKTIMAS memory layer under the fastmcp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def prefecthq_fastmcp_memory_search(query: str, namespace: str = "prefecthq_fastmcp", k: int = 3) -> list:
    """Search OKTIMAS memory for fastmcp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def prefecthq_fastmcp_get_info() -> dict:
    """Return fastmcp integration info for discovery/registry."""
    return {
        "name": "fastmcp",
        "repo": "https://github.com/prefecthq/fastmcp",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _PREFECTHQ_FASTMCP_AVAILABLE,
        "load_error": _PREFECTHQ_FASTMCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_prefecthq_fastmcp_available",
            "prefecthq_fastmcp_memory_add",
            "prefecthq_fastmcp_memory_search",
        ],
    }


__all__ = [
    "is_prefecthq_fastmcp_available",
    "prefecthq_fastmcp_memory_add",
    "prefecthq_fastmcp_memory_search",
    "prefecthq_fastmcp_get_info",
]

if _PREFECTHQ_FASTMCP_AVAILABLE:
    _logger.info("fastmcp adapter configured")
else:
    _logger.debug("fastmcp adapter not configured")
