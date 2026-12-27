"""polarsource/polar integration for OKTIMAS.

polarsource/polar (license unverified) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/polarsource/polar

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('POLARSOURCE_POLAR_URL',)
_POLARSOURCE_POLAR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _POLARSOURCE_POLAR_ENDPOINT = _val
        break
_POLARSOURCE_POLAR_AVAILABLE = bool(_POLARSOURCE_POLAR_ENDPOINT)
_POLARSOURCE_POLAR_IMPORT_ERROR = None if _POLARSOURCE_POLAR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the polarsource/polar adapter"
)


_logger = logging.getLogger("oktimas.polarsource_polar")


def is_polarsource_polar_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _POLARSOURCE_POLAR_AVAILABLE


def polarsource_polar_memory_add(text: str, namespace: str = "polarsource_polar") -> str:
    """Store a note in the OKTIMAS memory layer under the polarsource/polar namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def polarsource_polar_memory_search(query: str, namespace: str = "polarsource_polar", k: int = 3) -> list:
    """Search OKTIMAS memory for polarsource/polar notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def polarsource_polar_get_info() -> dict:
    """Return polarsource/polar integration info for discovery/registry."""
    return {
        "name": "polarsource/polar",
        "repo": "https://github.com/polarsource/polar",
        "license": "unverified",
        "kind": "adapter",
        "available": _POLARSOURCE_POLAR_AVAILABLE,
        "load_error": _POLARSOURCE_POLAR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_polarsource_polar_available",
            "polarsource_polar_memory_add",
            "polarsource_polar_memory_search",
        ],
    }


__all__ = [
    "is_polarsource_polar_available",
    "polarsource_polar_memory_add",
    "polarsource_polar_memory_search",
    "polarsource_polar_get_info",
]

if _POLARSOURCE_POLAR_AVAILABLE:
    _logger.info("polarsource/polar adapter configured")
else:
    _logger.debug("polarsource/polar adapter not configured")
