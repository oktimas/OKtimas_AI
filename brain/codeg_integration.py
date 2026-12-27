"""codeg integration for OKTIMAS.

codeg (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/spacering-net/codeg

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CODEG_URL',)
_CODEG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CODEG_ENDPOINT = _val
        break
_CODEG_AVAILABLE = bool(_CODEG_ENDPOINT)
_CODEG_IMPORT_ERROR = None if _CODEG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the codeg adapter"
)


_logger = logging.getLogger("oktimas.codeg")


def is_codeg_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CODEG_AVAILABLE


def codeg_memory_add(text: str, namespace: str = "codeg") -> str:
    """Store a note in the OKTIMAS memory layer under the codeg namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def codeg_memory_search(query: str, namespace: str = "codeg", k: int = 3) -> list:
    """Search OKTIMAS memory for codeg notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def codeg_get_info() -> dict:
    """Return codeg integration info for discovery/registry."""
    return {
        "name": "codeg",
        "repo": "https://github.com/spacering-net/codeg",
        "license": "unverified",
        "kind": "adapter",
        "available": _CODEG_AVAILABLE,
        "load_error": _CODEG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_codeg_available",
            "codeg_memory_add",
            "codeg_memory_search",
        ],
    }


__all__ = [
    "is_codeg_available",
    "codeg_memory_add",
    "codeg_memory_search",
    "codeg_get_info",
]

if _CODEG_AVAILABLE:
    _logger.info("codeg adapter configured")
else:
    _logger.debug("codeg adapter not configured")
