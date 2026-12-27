"""camunda integration for OKTIMAS.

camunda (unverified) [1447] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/camunda/camunda

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CAMUNDA_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CAMUNDA_2_ENDPOINT = _val
        break
_CAMUNDA_2_AVAILABLE = bool(_CAMUNDA_2_ENDPOINT)
_CAMUNDA_2_IMPORT_ERROR = None if _CAMUNDA_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the camunda adapter"
)


_logger = logging.getLogger("oktimas.camunda_2")


def is_camunda_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CAMUNDA_2_AVAILABLE


def camunda_2_memory_add(text: str, namespace: str = "camunda_2") -> str:
    """Store a note in the OKTIMAS memory layer under the camunda namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def camunda_2_memory_search(query: str, namespace: str = "camunda_2", k: int = 3) -> list:
    """Search OKTIMAS memory for camunda notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def camunda_2_get_info() -> dict:
    """Return camunda integration info for discovery/registry."""
    return {
        "name": "camunda",
        "repo": "https://github.com/camunda/camunda",
        "license": "unverified",
        "kind": "adapter",
        "available": _CAMUNDA_2_AVAILABLE,
        "load_error": _CAMUNDA_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_camunda_2_available",
            "camunda_2_memory_add",
            "camunda_2_memory_search",
        ],
    }


__all__ = [
    "is_camunda_2_available",
    "camunda_2_memory_add",
    "camunda_2_memory_search",
    "camunda_2_get_info",
]

if _CAMUNDA_2_AVAILABLE:
    _logger.info("camunda adapter configured")
else:
    _logger.debug("camunda adapter not configured")
