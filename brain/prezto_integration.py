"""prezto integration for OKTIMAS.

prezto (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sorin-ionescu/prezto

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PREZTO_URL',)
_PREZTO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PREZTO_ENDPOINT = _val
        break
_PREZTO_AVAILABLE = bool(_PREZTO_ENDPOINT)
_PREZTO_IMPORT_ERROR = None if _PREZTO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the prezto adapter"
)


_logger = logging.getLogger("oktimas.prezto")


def is_prezto_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PREZTO_AVAILABLE


def prezto_memory_add(text: str, namespace: str = "prezto") -> str:
    """Store a note in the OKTIMAS memory layer under the prezto namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def prezto_memory_search(query: str, namespace: str = "prezto", k: int = 3) -> list:
    """Search OKTIMAS memory for prezto notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def prezto_get_info() -> dict:
    """Return prezto integration info for discovery/registry."""
    return {
        "name": "prezto",
        "repo": "https://github.com/sorin-ionescu/prezto",
        "license": "unverified",
        "kind": "adapter",
        "available": _PREZTO_AVAILABLE,
        "load_error": _PREZTO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_prezto_available",
            "prezto_memory_add",
            "prezto_memory_search",
        ],
    }


__all__ = [
    "is_prezto_available",
    "prezto_memory_add",
    "prezto_memory_search",
    "prezto_get_info",
]

if _PREZTO_AVAILABLE:
    _logger.info("prezto adapter configured")
else:
    _logger.debug("prezto adapter not configured")
