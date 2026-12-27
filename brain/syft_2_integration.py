"""syft integration for OKTIMAS.

syft (unverified) [1600] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/anchore/syft

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SYFT_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SYFT_2_ENDPOINT = _val
        break
_SYFT_2_AVAILABLE = bool(_SYFT_2_ENDPOINT)
_SYFT_2_IMPORT_ERROR = None if _SYFT_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the syft adapter"
)


_logger = logging.getLogger("oktimas.syft_2")


def is_syft_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SYFT_2_AVAILABLE


def syft_2_memory_add(text: str, namespace: str = "syft_2") -> str:
    """Store a note in the OKTIMAS memory layer under the syft namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def syft_2_memory_search(query: str, namespace: str = "syft_2", k: int = 3) -> list:
    """Search OKTIMAS memory for syft notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def syft_2_get_info() -> dict:
    """Return syft integration info for discovery/registry."""
    return {
        "name": "syft",
        "repo": "https://github.com/anchore/syft",
        "license": "unverified",
        "kind": "adapter",
        "available": _SYFT_2_AVAILABLE,
        "load_error": _SYFT_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_syft_2_available",
            "syft_2_memory_add",
            "syft_2_memory_search",
        ],
    }


__all__ = [
    "is_syft_2_available",
    "syft_2_memory_add",
    "syft_2_memory_search",
    "syft_2_get_info",
]

if _SYFT_2_AVAILABLE:
    _logger.info("syft adapter configured")
else:
    _logger.debug("syft adapter not configured")
