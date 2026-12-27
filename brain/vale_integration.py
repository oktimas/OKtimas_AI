"""vale-cli/vale integration for OKTIMAS.

vale-cli/vale (MIT) [1658] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vale-cli/vale

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VALE_URL',)
_VALE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VALE_ENDPOINT = _val
        break
_VALE_AVAILABLE = bool(_VALE_ENDPOINT)
_VALE_IMPORT_ERROR = None if _VALE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the vale-cli/vale adapter"
)


_logger = logging.getLogger("oktimas.vale")


def is_vale_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VALE_AVAILABLE


def vale_memory_add(text: str, namespace: str = "vale") -> str:
    """Store a note in the OKTIMAS memory layer under the vale-cli/vale namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vale_memory_search(query: str, namespace: str = "vale", k: int = 3) -> list:
    """Search OKTIMAS memory for vale-cli/vale notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vale_get_info() -> dict:
    """Return vale-cli/vale integration info for discovery/registry."""
    return {
        "name": "vale-cli/vale",
        "repo": "https://github.com/vale-cli/vale",
        "license": "MIT",
        "kind": "adapter",
        "available": _VALE_AVAILABLE,
        "load_error": _VALE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vale_available",
            "vale_memory_add",
            "vale_memory_search",
        ],
    }


__all__ = [
    "is_vale_available",
    "vale_memory_add",
    "vale_memory_search",
    "vale_get_info",
]

if _VALE_AVAILABLE:
    _logger.info("vale-cli/vale adapter configured")
else:
    _logger.debug("vale-cli/vale adapter not configured")
