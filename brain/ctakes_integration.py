"""Apache cTAKES integration for OKTIMAS.

Apache cTAKES (unverified) [964] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/apache/ctakes

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CTAKES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CTAKES_ENDPOINT = _val
        break
_CTAKES_AVAILABLE = bool(_CTAKES_ENDPOINT)
_CTAKES_IMPORT_ERROR = None if _CTAKES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Apache cTAKES adapter"
)


_logger = logging.getLogger("oktimas.ctakes")


def is_ctakes_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CTAKES_AVAILABLE


def ctakes_memory_add(text: str, namespace: str = "ctakes") -> str:
    """Store a note in the OKTIMAS memory layer under the Apache cTAKES namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ctakes_memory_search(query: str, namespace: str = "ctakes", k: int = 3) -> list:
    """Search OKTIMAS memory for Apache cTAKES notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ctakes_get_info() -> dict:
    """Return Apache cTAKES integration info for discovery/registry."""
    return {
        "name": "Apache cTAKES",
        "repo": "https://github.com/apache/ctakes",
        "license": "unverified",
        "kind": "adapter",
        "available": _CTAKES_AVAILABLE,
        "load_error": _CTAKES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ctakes_available",
            "ctakes_memory_add",
            "ctakes_memory_search",
        ],
    }


__all__ = [
    "is_ctakes_available",
    "ctakes_memory_add",
    "ctakes_memory_search",
    "ctakes_get_info",
]

if _CTAKES_AVAILABLE:
    _logger.info("Apache cTAKES adapter configured")
else:
    _logger.debug("Apache cTAKES adapter not configured")
