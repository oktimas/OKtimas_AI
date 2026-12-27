"""forge integration for OKTIMAS.

forge (MIT) [123] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/antoinezambelli/forge

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FORGE_URL',)
_FORGE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FORGE_ENDPOINT = _val
        break
_FORGE_AVAILABLE = bool(_FORGE_ENDPOINT)
_FORGE_IMPORT_ERROR = None if _FORGE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the forge adapter"
)


_logger = logging.getLogger("oktimas.forge")


def is_forge_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FORGE_AVAILABLE


def forge_memory_add(text: str, namespace: str = "forge") -> str:
    """Store a note in the OKTIMAS memory layer under the forge namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def forge_memory_search(query: str, namespace: str = "forge", k: int = 3) -> list:
    """Search OKTIMAS memory for forge notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def forge_get_info() -> dict:
    """Return forge integration info for discovery/registry."""
    return {
        "name": "forge",
        "repo": "https://github.com/antoinezambelli/forge",
        "license": "MIT",
        "kind": "adapter",
        "available": _FORGE_AVAILABLE,
        "load_error": _FORGE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_forge_available",
            "forge_memory_add",
            "forge_memory_search",
        ],
    }


__all__ = [
    "is_forge_available",
    "forge_memory_add",
    "forge_memory_search",
    "forge_get_info",
]

if _FORGE_AVAILABLE:
    _logger.info("forge adapter configured")
else:
    _logger.debug("forge adapter not configured")
