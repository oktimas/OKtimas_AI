"""Lightpanda integration for OKTIMAS.

Lightpanda (AGPL-3.0) [B78] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lightpanda-io/browser

License: AGPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIGHTPANDA_BIN',)
_LIGHTPANDA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIGHTPANDA_ENDPOINT = _val
        break
_LIGHTPANDA_AVAILABLE = bool(_LIGHTPANDA_ENDPOINT)
_LIGHTPANDA_IMPORT_ERROR = None if _LIGHTPANDA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Lightpanda adapter"
)


_logger = logging.getLogger("oktimas.lightpanda")


def is_lightpanda_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIGHTPANDA_AVAILABLE


def lightpanda_memory_add(text: str, namespace: str = "lightpanda") -> str:
    """Store a note in the OKTIMAS memory layer under the Lightpanda namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lightpanda_memory_search(query: str, namespace: str = "lightpanda", k: int = 3) -> list:
    """Search OKTIMAS memory for Lightpanda notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lightpanda_get_info() -> dict:
    """Return Lightpanda integration info for discovery/registry."""
    return {
        "name": "Lightpanda",
        "repo": "https://github.com/lightpanda-io/browser",
        "license": "AGPL-3.0",
        "kind": "adapter",
        "available": _LIGHTPANDA_AVAILABLE,
        "load_error": _LIGHTPANDA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lightpanda_available",
            "lightpanda_memory_add",
            "lightpanda_memory_search",
        ],
    }


__all__ = [
    "is_lightpanda_available",
    "lightpanda_memory_add",
    "lightpanda_memory_search",
    "lightpanda_get_info",
]

if _LIGHTPANDA_AVAILABLE:
    _logger.info("Lightpanda adapter configured")
else:
    _logger.debug("Lightpanda adapter not configured")
