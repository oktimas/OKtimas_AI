"""DesktopCommanderMCP integration for OKTIMAS.

DesktopCommanderMCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wonderwhy-er/DesktopCommanderMCP

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DESKTOPCOMMANDERMCP_URL',)
_DESKTOPCOMMANDERMCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DESKTOPCOMMANDERMCP_ENDPOINT = _val
        break
_DESKTOPCOMMANDERMCP_AVAILABLE = bool(_DESKTOPCOMMANDERMCP_ENDPOINT)
_DESKTOPCOMMANDERMCP_IMPORT_ERROR = None if _DESKTOPCOMMANDERMCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DesktopCommanderMCP adapter"
)


_logger = logging.getLogger("oktimas.desktopcommandermcp")


def is_desktopcommandermcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DESKTOPCOMMANDERMCP_AVAILABLE


def desktopcommandermcp_memory_add(text: str, namespace: str = "desktopcommandermcp") -> str:
    """Store a note in the OKTIMAS memory layer under the DesktopCommanderMCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def desktopcommandermcp_memory_search(query: str, namespace: str = "desktopcommandermcp", k: int = 3) -> list:
    """Search OKTIMAS memory for DesktopCommanderMCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def desktopcommandermcp_get_info() -> dict:
    """Return DesktopCommanderMCP integration info for discovery/registry."""
    return {
        "name": "DesktopCommanderMCP",
        "repo": "https://github.com/wonderwhy-er/DesktopCommanderMCP",
        "license": "unverified",
        "kind": "adapter",
        "available": _DESKTOPCOMMANDERMCP_AVAILABLE,
        "load_error": _DESKTOPCOMMANDERMCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_desktopcommandermcp_available",
            "desktopcommandermcp_memory_add",
            "desktopcommandermcp_memory_search",
        ],
    }


__all__ = [
    "is_desktopcommandermcp_available",
    "desktopcommandermcp_memory_add",
    "desktopcommandermcp_memory_search",
    "desktopcommandermcp_get_info",
]

if _DESKTOPCOMMANDERMCP_AVAILABLE:
    _logger.info("DesktopCommanderMCP adapter configured")
else:
    _logger.debug("DesktopCommanderMCP adapter not configured")
