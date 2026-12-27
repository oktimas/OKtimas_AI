"""fides integration for OKTIMAS.

fides (unverified) [1590] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ethyca/fides

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FIDES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FIDES_ENDPOINT = _val
        break
_FIDES_AVAILABLE = bool(_FIDES_ENDPOINT)
_FIDES_IMPORT_ERROR = None if _FIDES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the fides adapter"
)


_logger = logging.getLogger("oktimas.fides")


def is_fides_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FIDES_AVAILABLE


def fides_memory_add(text: str, namespace: str = "fides") -> str:
    """Store a note in the OKTIMAS memory layer under the fides namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fides_memory_search(query: str, namespace: str = "fides", k: int = 3) -> list:
    """Search OKTIMAS memory for fides notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fides_get_info() -> dict:
    """Return fides integration info for discovery/registry."""
    return {
        "name": "fides",
        "repo": "https://github.com/ethyca/fides",
        "license": "unverified",
        "kind": "adapter",
        "available": _FIDES_AVAILABLE,
        "load_error": _FIDES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fides_available",
            "fides_memory_add",
            "fides_memory_search",
        ],
    }


__all__ = [
    "is_fides_available",
    "fides_memory_add",
    "fides_memory_search",
    "fides_get_info",
]

if _FIDES_AVAILABLE:
    _logger.info("fides adapter configured")
else:
    _logger.debug("fides adapter not configured")
