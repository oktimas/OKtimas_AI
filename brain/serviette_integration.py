"""serviette integration for OKTIMAS.

serviette (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pathwaycom/serviette

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SERVIETTE_URL',)
_SERVIETTE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SERVIETTE_ENDPOINT = _val
        break
_SERVIETTE_AVAILABLE = bool(_SERVIETTE_ENDPOINT)
_SERVIETTE_IMPORT_ERROR = None if _SERVIETTE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the serviette adapter"
)


_logger = logging.getLogger("oktimas.serviette")


def is_serviette_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SERVIETTE_AVAILABLE


def serviette_memory_add(text: str, namespace: str = "serviette") -> str:
    """Store a note in the OKTIMAS memory layer under the serviette namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def serviette_memory_search(query: str, namespace: str = "serviette", k: int = 3) -> list:
    """Search OKTIMAS memory for serviette notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def serviette_get_info() -> dict:
    """Return serviette integration info for discovery/registry."""
    return {
        "name": "serviette",
        "repo": "https://github.com/pathwaycom/serviette",
        "license": "unverified",
        "kind": "adapter",
        "available": _SERVIETTE_AVAILABLE,
        "load_error": _SERVIETTE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_serviette_available",
            "serviette_memory_add",
            "serviette_memory_search",
        ],
    }


__all__ = [
    "is_serviette_available",
    "serviette_memory_add",
    "serviette_memory_search",
    "serviette_get_info",
]

if _SERVIETTE_AVAILABLE:
    _logger.info("serviette adapter configured")
else:
    _logger.debug("serviette adapter not configured")
