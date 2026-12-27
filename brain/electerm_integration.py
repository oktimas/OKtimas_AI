"""electerm integration for OKTIMAS.

electerm (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/electerm/electerm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ELECTERM_URL',)
_ELECTERM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ELECTERM_ENDPOINT = _val
        break
_ELECTERM_AVAILABLE = bool(_ELECTERM_ENDPOINT)
_ELECTERM_IMPORT_ERROR = None if _ELECTERM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the electerm adapter"
)


_logger = logging.getLogger("oktimas.electerm")


def is_electerm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ELECTERM_AVAILABLE


def electerm_memory_add(text: str, namespace: str = "electerm") -> str:
    """Store a note in the OKTIMAS memory layer under the electerm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def electerm_memory_search(query: str, namespace: str = "electerm", k: int = 3) -> list:
    """Search OKTIMAS memory for electerm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def electerm_get_info() -> dict:
    """Return electerm integration info for discovery/registry."""
    return {
        "name": "electerm",
        "repo": "https://github.com/electerm/electerm",
        "license": "unverified",
        "kind": "adapter",
        "available": _ELECTERM_AVAILABLE,
        "load_error": _ELECTERM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_electerm_available",
            "electerm_memory_add",
            "electerm_memory_search",
        ],
    }


__all__ = [
    "is_electerm_available",
    "electerm_memory_add",
    "electerm_memory_search",
    "electerm_get_info",
]

if _ELECTERM_AVAILABLE:
    _logger.info("electerm adapter configured")
else:
    _logger.debug("electerm adapter not configured")
