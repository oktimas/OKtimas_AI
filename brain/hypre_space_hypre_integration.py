"""hypre-space/hypre integration for OKTIMAS.

hypre-space/hypre (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hypre-space/hypre

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HYPRE_SPACE_HYPRE_URL',)
_HYPRE_SPACE_HYPRE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HYPRE_SPACE_HYPRE_ENDPOINT = _val
        break
_HYPRE_SPACE_HYPRE_AVAILABLE = bool(_HYPRE_SPACE_HYPRE_ENDPOINT)
_HYPRE_SPACE_HYPRE_IMPORT_ERROR = None if _HYPRE_SPACE_HYPRE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the hypre-space/hypre adapter"
)


_logger = logging.getLogger("oktimas.hypre_space_hypre")


def is_hypre_space_hypre_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HYPRE_SPACE_HYPRE_AVAILABLE


def hypre_space_hypre_memory_add(text: str, namespace: str = "hypre_space_hypre") -> str:
    """Store a note in the OKTIMAS memory layer under the hypre-space/hypre namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hypre_space_hypre_memory_search(query: str, namespace: str = "hypre_space_hypre", k: int = 3) -> list:
    """Search OKTIMAS memory for hypre-space/hypre notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hypre_space_hypre_get_info() -> dict:
    """Return hypre-space/hypre integration info for discovery/registry."""
    return {
        "name": "hypre-space/hypre",
        "repo": "https://github.com/hypre-space/hypre",
        "license": "unverified",
        "kind": "adapter",
        "available": _HYPRE_SPACE_HYPRE_AVAILABLE,
        "load_error": _HYPRE_SPACE_HYPRE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hypre_space_hypre_available",
            "hypre_space_hypre_memory_add",
            "hypre_space_hypre_memory_search",
        ],
    }


__all__ = [
    "is_hypre_space_hypre_available",
    "hypre_space_hypre_memory_add",
    "hypre_space_hypre_memory_search",
    "hypre_space_hypre_get_info",
]

if _HYPRE_SPACE_HYPRE_AVAILABLE:
    _logger.info("hypre-space/hypre adapter configured")
else:
    _logger.debug("hypre-space/hypre adapter not configured")
