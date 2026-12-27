"""fastfetch integration for OKTIMAS.

fastfetch (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fastfetch-cli/fastfetch

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FASTFETCH_URL',)
_FASTFETCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FASTFETCH_ENDPOINT = _val
        break
_FASTFETCH_AVAILABLE = bool(_FASTFETCH_ENDPOINT)
_FASTFETCH_IMPORT_ERROR = None if _FASTFETCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the fastfetch adapter"
)


_logger = logging.getLogger("oktimas.fastfetch")


def is_fastfetch_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FASTFETCH_AVAILABLE


def fastfetch_memory_add(text: str, namespace: str = "fastfetch") -> str:
    """Store a note in the OKTIMAS memory layer under the fastfetch namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fastfetch_memory_search(query: str, namespace: str = "fastfetch", k: int = 3) -> list:
    """Search OKTIMAS memory for fastfetch notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fastfetch_get_info() -> dict:
    """Return fastfetch integration info for discovery/registry."""
    return {
        "name": "fastfetch",
        "repo": "https://github.com/fastfetch-cli/fastfetch",
        "license": "unverified",
        "kind": "adapter",
        "available": _FASTFETCH_AVAILABLE,
        "load_error": _FASTFETCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fastfetch_available",
            "fastfetch_memory_add",
            "fastfetch_memory_search",
        ],
    }


__all__ = [
    "is_fastfetch_available",
    "fastfetch_memory_add",
    "fastfetch_memory_search",
    "fastfetch_get_info",
]

if _FASTFETCH_AVAILABLE:
    _logger.info("fastfetch adapter configured")
else:
    _logger.debug("fastfetch adapter not configured")
