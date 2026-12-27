"""holaOS integration for OKTIMAS.

holaOS (NOASSERTION) [32] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/holaboss-ai/holaOS

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HOLAOS_URL',)
_HOLAOS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HOLAOS_ENDPOINT = _val
        break
_HOLAOS_AVAILABLE = bool(_HOLAOS_ENDPOINT)
_HOLAOS_IMPORT_ERROR = None if _HOLAOS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the holaOS adapter"
)


_logger = logging.getLogger("oktimas.holaos")


def is_holaos_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HOLAOS_AVAILABLE


def holaos_memory_add(text: str, namespace: str = "holaos") -> str:
    """Store a note in the OKTIMAS memory layer under the holaOS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def holaos_memory_search(query: str, namespace: str = "holaos", k: int = 3) -> list:
    """Search OKTIMAS memory for holaOS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def holaos_get_info() -> dict:
    """Return holaOS integration info for discovery/registry."""
    return {
        "name": "holaOS",
        "repo": "https://github.com/holaboss-ai/holaOS",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _HOLAOS_AVAILABLE,
        "load_error": _HOLAOS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_holaos_available",
            "holaos_memory_add",
            "holaos_memory_search",
        ],
    }


__all__ = [
    "is_holaos_available",
    "holaos_memory_add",
    "holaos_memory_search",
    "holaos_get_info",
]

if _HOLAOS_AVAILABLE:
    _logger.info("holaOS adapter configured")
else:
    _logger.debug("holaOS adapter not configured")
