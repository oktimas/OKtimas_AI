"""zellij integration for OKTIMAS.

zellij (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zellij-org/zellij

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ZELLIJ_URL',)
_ZELLIJ_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZELLIJ_ENDPOINT = _val
        break
_ZELLIJ_AVAILABLE = bool(_ZELLIJ_ENDPOINT)
_ZELLIJ_IMPORT_ERROR = None if _ZELLIJ_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the zellij adapter"
)


_logger = logging.getLogger("oktimas.zellij")


def is_zellij_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZELLIJ_AVAILABLE


def zellij_memory_add(text: str, namespace: str = "zellij") -> str:
    """Store a note in the OKTIMAS memory layer under the zellij namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zellij_memory_search(query: str, namespace: str = "zellij", k: int = 3) -> list:
    """Search OKTIMAS memory for zellij notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zellij_get_info() -> dict:
    """Return zellij integration info for discovery/registry."""
    return {
        "name": "zellij",
        "repo": "https://github.com/zellij-org/zellij",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZELLIJ_AVAILABLE,
        "load_error": _ZELLIJ_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zellij_available",
            "zellij_memory_add",
            "zellij_memory_search",
        ],
    }


__all__ = [
    "is_zellij_available",
    "zellij_memory_add",
    "zellij_memory_search",
    "zellij_get_info",
]

if _ZELLIJ_AVAILABLE:
    _logger.info("zellij adapter configured")
else:
    _logger.debug("zellij adapter not configured")
