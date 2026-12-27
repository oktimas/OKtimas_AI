"""atuin integration for OKTIMAS.

atuin (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/atuinsh/atuin

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ATUIN_URL',)
_ATUIN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ATUIN_ENDPOINT = _val
        break
_ATUIN_AVAILABLE = bool(_ATUIN_ENDPOINT)
_ATUIN_IMPORT_ERROR = None if _ATUIN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the atuin adapter"
)


_logger = logging.getLogger("oktimas.atuin")


def is_atuin_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ATUIN_AVAILABLE


def atuin_memory_add(text: str, namespace: str = "atuin") -> str:
    """Store a note in the OKTIMAS memory layer under the atuin namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def atuin_memory_search(query: str, namespace: str = "atuin", k: int = 3) -> list:
    """Search OKTIMAS memory for atuin notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def atuin_get_info() -> dict:
    """Return atuin integration info for discovery/registry."""
    return {
        "name": "atuin",
        "repo": "https://github.com/atuinsh/atuin",
        "license": "unverified",
        "kind": "adapter",
        "available": _ATUIN_AVAILABLE,
        "load_error": _ATUIN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_atuin_available",
            "atuin_memory_add",
            "atuin_memory_search",
        ],
    }


__all__ = [
    "is_atuin_available",
    "atuin_memory_add",
    "atuin_memory_search",
    "atuin_get_info",
]

if _ATUIN_AVAILABLE:
    _logger.info("atuin adapter configured")
else:
    _logger.debug("atuin adapter not configured")
