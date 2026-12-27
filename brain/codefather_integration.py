"""codefather integration for OKTIMAS.

codefather (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/liyupi/codefather

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CODEFATHER_URL',)
_CODEFATHER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CODEFATHER_ENDPOINT = _val
        break
_CODEFATHER_AVAILABLE = bool(_CODEFATHER_ENDPOINT)
_CODEFATHER_IMPORT_ERROR = None if _CODEFATHER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the codefather adapter"
)


_logger = logging.getLogger("oktimas.codefather")


def is_codefather_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CODEFATHER_AVAILABLE


def codefather_memory_add(text: str, namespace: str = "codefather") -> str:
    """Store a note in the OKTIMAS memory layer under the codefather namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def codefather_memory_search(query: str, namespace: str = "codefather", k: int = 3) -> list:
    """Search OKTIMAS memory for codefather notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def codefather_get_info() -> dict:
    """Return codefather integration info for discovery/registry."""
    return {
        "name": "codefather",
        "repo": "https://github.com/liyupi/codefather",
        "license": "unverified",
        "kind": "adapter",
        "available": _CODEFATHER_AVAILABLE,
        "load_error": _CODEFATHER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_codefather_available",
            "codefather_memory_add",
            "codefather_memory_search",
        ],
    }


__all__ = [
    "is_codefather_available",
    "codefather_memory_add",
    "codefather_memory_search",
    "codefather_get_info",
]

if _CODEFATHER_AVAILABLE:
    _logger.info("codefather adapter configured")
else:
    _logger.debug("codefather adapter not configured")
