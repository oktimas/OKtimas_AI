"""kaneo integration for OKTIMAS.

kaneo (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/usekaneo/kaneo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KANEO_URL',)
_KANEO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KANEO_ENDPOINT = _val
        break
_KANEO_AVAILABLE = bool(_KANEO_ENDPOINT)
_KANEO_IMPORT_ERROR = None if _KANEO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kaneo adapter"
)


_logger = logging.getLogger("oktimas.kaneo")


def is_kaneo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KANEO_AVAILABLE


def kaneo_memory_add(text: str, namespace: str = "kaneo") -> str:
    """Store a note in the OKTIMAS memory layer under the kaneo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kaneo_memory_search(query: str, namespace: str = "kaneo", k: int = 3) -> list:
    """Search OKTIMAS memory for kaneo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kaneo_get_info() -> dict:
    """Return kaneo integration info for discovery/registry."""
    return {
        "name": "kaneo",
        "repo": "https://github.com/usekaneo/kaneo",
        "license": "unverified",
        "kind": "adapter",
        "available": _KANEO_AVAILABLE,
        "load_error": _KANEO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kaneo_available",
            "kaneo_memory_add",
            "kaneo_memory_search",
        ],
    }


__all__ = [
    "is_kaneo_available",
    "kaneo_memory_add",
    "kaneo_memory_search",
    "kaneo_get_info",
]

if _KANEO_AVAILABLE:
    _logger.info("kaneo adapter configured")
else:
    _logger.debug("kaneo adapter not configured")
