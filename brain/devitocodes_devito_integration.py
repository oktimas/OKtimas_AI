"""devitocodes/devito integration for OKTIMAS.

devitocodes/devito (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/devitocodes/devito

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEVITOCODES_DEVITO_URL',)
_DEVITOCODES_DEVITO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEVITOCODES_DEVITO_ENDPOINT = _val
        break
_DEVITOCODES_DEVITO_AVAILABLE = bool(_DEVITOCODES_DEVITO_ENDPOINT)
_DEVITOCODES_DEVITO_IMPORT_ERROR = None if _DEVITOCODES_DEVITO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the devitocodes/devito adapter"
)


_logger = logging.getLogger("oktimas.devitocodes_devito")


def is_devitocodes_devito_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEVITOCODES_DEVITO_AVAILABLE


def devitocodes_devito_memory_add(text: str, namespace: str = "devitocodes_devito") -> str:
    """Store a note in the OKTIMAS memory layer under the devitocodes/devito namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def devitocodes_devito_memory_search(query: str, namespace: str = "devitocodes_devito", k: int = 3) -> list:
    """Search OKTIMAS memory for devitocodes/devito notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def devitocodes_devito_get_info() -> dict:
    """Return devitocodes/devito integration info for discovery/registry."""
    return {
        "name": "devitocodes/devito",
        "repo": "https://github.com/devitocodes/devito",
        "license": "unverified",
        "kind": "adapter",
        "available": _DEVITOCODES_DEVITO_AVAILABLE,
        "load_error": _DEVITOCODES_DEVITO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_devitocodes_devito_available",
            "devitocodes_devito_memory_add",
            "devitocodes_devito_memory_search",
        ],
    }


__all__ = [
    "is_devitocodes_devito_available",
    "devitocodes_devito_memory_add",
    "devitocodes_devito_memory_search",
    "devitocodes_devito_get_info",
]

if _DEVITOCODES_DEVITO_AVAILABLE:
    _logger.info("devitocodes/devito adapter configured")
else:
    _logger.debug("devitocodes/devito adapter not configured")
