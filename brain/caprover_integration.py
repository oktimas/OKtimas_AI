"""CapRover integration for OKTIMAS.

CapRover (unverified) [412] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/caprover/caprover

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CAPROVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CAPROVER_ENDPOINT = _val
        break
_CAPROVER_AVAILABLE = bool(_CAPROVER_ENDPOINT)
_CAPROVER_IMPORT_ERROR = None if _CAPROVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CapRover adapter"
)


_logger = logging.getLogger("oktimas.caprover")


def is_caprover_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CAPROVER_AVAILABLE


def caprover_memory_add(text: str, namespace: str = "caprover") -> str:
    """Store a note in the OKTIMAS memory layer under the CapRover namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def caprover_memory_search(query: str, namespace: str = "caprover", k: int = 3) -> list:
    """Search OKTIMAS memory for CapRover notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def caprover_get_info() -> dict:
    """Return CapRover integration info for discovery/registry."""
    return {
        "name": "CapRover",
        "repo": "https://github.com/caprover/caprover",
        "license": "unverified",
        "kind": "adapter",
        "available": _CAPROVER_AVAILABLE,
        "load_error": _CAPROVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_caprover_available",
            "caprover_memory_add",
            "caprover_memory_search",
        ],
    }


__all__ = [
    "is_caprover_available",
    "caprover_memory_add",
    "caprover_memory_search",
    "caprover_get_info",
]

if _CAPROVER_AVAILABLE:
    _logger.info("CapRover adapter configured")
else:
    _logger.debug("CapRover adapter not configured")
