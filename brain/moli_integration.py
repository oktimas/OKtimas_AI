"""moli integration for OKTIMAS.

moli (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lexmount/moli

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MOLI_URL',)
_MOLI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MOLI_ENDPOINT = _val
        break
_MOLI_AVAILABLE = bool(_MOLI_ENDPOINT)
_MOLI_IMPORT_ERROR = None if _MOLI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the moli adapter"
)


_logger = logging.getLogger("oktimas.moli")


def is_moli_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MOLI_AVAILABLE


def moli_memory_add(text: str, namespace: str = "moli") -> str:
    """Store a note in the OKTIMAS memory layer under the moli namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def moli_memory_search(query: str, namespace: str = "moli", k: int = 3) -> list:
    """Search OKTIMAS memory for moli notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def moli_get_info() -> dict:
    """Return moli integration info for discovery/registry."""
    return {
        "name": "moli",
        "repo": "https://github.com/lexmount/moli",
        "license": "unverified",
        "kind": "adapter",
        "available": _MOLI_AVAILABLE,
        "load_error": _MOLI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_moli_available",
            "moli_memory_add",
            "moli_memory_search",
        ],
    }


__all__ = [
    "is_moli_available",
    "moli_memory_add",
    "moli_memory_search",
    "moli_get_info",
]

if _MOLI_AVAILABLE:
    _logger.info("moli adapter configured")
else:
    _logger.debug("moli adapter not configured")
