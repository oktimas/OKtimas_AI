"""deal.II integration for OKTIMAS.

deal.II (unverified) [887] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dealii/dealii

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DEALII_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEALII_ENDPOINT = _val
        break
_DEALII_AVAILABLE = bool(_DEALII_ENDPOINT)
_DEALII_IMPORT_ERROR = None if _DEALII_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the deal.II adapter"
)


_logger = logging.getLogger("oktimas.dealii")


def is_dealii_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEALII_AVAILABLE


def dealii_memory_add(text: str, namespace: str = "dealii") -> str:
    """Store a note in the OKTIMAS memory layer under the deal.II namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dealii_memory_search(query: str, namespace: str = "dealii", k: int = 3) -> list:
    """Search OKTIMAS memory for deal.II notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dealii_get_info() -> dict:
    """Return deal.II integration info for discovery/registry."""
    return {
        "name": "deal.II",
        "repo": "https://github.com/dealii/dealii",
        "license": "unverified",
        "kind": "adapter",
        "available": _DEALII_AVAILABLE,
        "load_error": _DEALII_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dealii_available",
            "dealii_memory_add",
            "dealii_memory_search",
        ],
    }


__all__ = [
    "is_dealii_available",
    "dealii_memory_add",
    "dealii_memory_search",
    "dealii_get_info",
]

if _DEALII_AVAILABLE:
    _logger.info("deal.II adapter configured")
else:
    _logger.debug("deal.II adapter not configured")
