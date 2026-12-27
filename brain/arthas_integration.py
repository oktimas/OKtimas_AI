"""arthas integration for OKTIMAS.

arthas (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/alibaba/arthas

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ARTHAS_URL',)
_ARTHAS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ARTHAS_ENDPOINT = _val
        break
_ARTHAS_AVAILABLE = bool(_ARTHAS_ENDPOINT)
_ARTHAS_IMPORT_ERROR = None if _ARTHAS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the arthas adapter"
)


_logger = logging.getLogger("oktimas.arthas")


def is_arthas_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ARTHAS_AVAILABLE


def arthas_memory_add(text: str, namespace: str = "arthas") -> str:
    """Store a note in the OKTIMAS memory layer under the arthas namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def arthas_memory_search(query: str, namespace: str = "arthas", k: int = 3) -> list:
    """Search OKTIMAS memory for arthas notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def arthas_get_info() -> dict:
    """Return arthas integration info for discovery/registry."""
    return {
        "name": "arthas",
        "repo": "https://github.com/alibaba/arthas",
        "license": "unverified",
        "kind": "adapter",
        "available": _ARTHAS_AVAILABLE,
        "load_error": _ARTHAS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_arthas_available",
            "arthas_memory_add",
            "arthas_memory_search",
        ],
    }


__all__ = [
    "is_arthas_available",
    "arthas_memory_add",
    "arthas_memory_search",
    "arthas_get_info",
]

if _ARTHAS_AVAILABLE:
    _logger.info("arthas adapter configured")
else:
    _logger.debug("arthas adapter not configured")
