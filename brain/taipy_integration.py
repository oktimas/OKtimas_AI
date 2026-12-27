"""taipy integration for OKTIMAS.

taipy (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Avaiga/taipy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TAIPY_URL',)
_TAIPY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TAIPY_ENDPOINT = _val
        break
_TAIPY_AVAILABLE = bool(_TAIPY_ENDPOINT)
_TAIPY_IMPORT_ERROR = None if _TAIPY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the taipy adapter"
)


_logger = logging.getLogger("oktimas.taipy")


def is_taipy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TAIPY_AVAILABLE


def taipy_memory_add(text: str, namespace: str = "taipy") -> str:
    """Store a note in the OKTIMAS memory layer under the taipy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def taipy_memory_search(query: str, namespace: str = "taipy", k: int = 3) -> list:
    """Search OKTIMAS memory for taipy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def taipy_get_info() -> dict:
    """Return taipy integration info for discovery/registry."""
    return {
        "name": "taipy",
        "repo": "https://github.com/Avaiga/taipy",
        "license": "unverified",
        "kind": "adapter",
        "available": _TAIPY_AVAILABLE,
        "load_error": _TAIPY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_taipy_available",
            "taipy_memory_add",
            "taipy_memory_search",
        ],
    }


__all__ = [
    "is_taipy_available",
    "taipy_memory_add",
    "taipy_memory_search",
    "taipy_get_info",
]

if _TAIPY_AVAILABLE:
    _logger.info("taipy adapter configured")
else:
    _logger.debug("taipy adapter not configured")
