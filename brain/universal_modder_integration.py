"""universal-modder integration for OKTIMAS.

universal-modder (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rehan-remade/universal-modder

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UNIVERSAL_MODDER_URL',)
_UNIVERSAL_MODDER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UNIVERSAL_MODDER_ENDPOINT = _val
        break
_UNIVERSAL_MODDER_AVAILABLE = bool(_UNIVERSAL_MODDER_ENDPOINT)
_UNIVERSAL_MODDER_IMPORT_ERROR = None if _UNIVERSAL_MODDER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the universal-modder adapter"
)


_logger = logging.getLogger("oktimas.universal_modder")


def is_universal_modder_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UNIVERSAL_MODDER_AVAILABLE


def universal_modder_memory_add(text: str, namespace: str = "universal_modder") -> str:
    """Store a note in the OKTIMAS memory layer under the universal-modder namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def universal_modder_memory_search(query: str, namespace: str = "universal_modder", k: int = 3) -> list:
    """Search OKTIMAS memory for universal-modder notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def universal_modder_get_info() -> dict:
    """Return universal-modder integration info for discovery/registry."""
    return {
        "name": "universal-modder",
        "repo": "https://github.com/rehan-remade/universal-modder",
        "license": "unverified",
        "kind": "adapter",
        "available": _UNIVERSAL_MODDER_AVAILABLE,
        "load_error": _UNIVERSAL_MODDER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_universal_modder_available",
            "universal_modder_memory_add",
            "universal_modder_memory_search",
        ],
    }


__all__ = [
    "is_universal_modder_available",
    "universal_modder_memory_add",
    "universal_modder_memory_search",
    "universal_modder_get_info",
]

if _UNIVERSAL_MODDER_AVAILABLE:
    _logger.info("universal-modder adapter configured")
else:
    _logger.debug("universal-modder adapter not configured")
