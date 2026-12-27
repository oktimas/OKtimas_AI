"""kepler integration for OKTIMAS.

kepler (license Apache-2.0) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sustainable-computing-io/kepler

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KEPLER_URL',)
_KEPLER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KEPLER_ENDPOINT = _val
        break
_KEPLER_AVAILABLE = bool(_KEPLER_ENDPOINT)
_KEPLER_IMPORT_ERROR = None if _KEPLER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kepler adapter"
)


_logger = logging.getLogger("oktimas.kepler")


def is_kepler_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KEPLER_AVAILABLE


def kepler_memory_add(text: str, namespace: str = "kepler") -> str:
    """Store a note in the OKTIMAS memory layer under the kepler namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kepler_memory_search(query: str, namespace: str = "kepler", k: int = 3) -> list:
    """Search OKTIMAS memory for kepler notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kepler_get_info() -> dict:
    """Return kepler integration info for discovery/registry."""
    return {
        "name": "kepler",
        "repo": "https://github.com/sustainable-computing-io/kepler",
        "license": "unverified",
        "kind": "adapter",
        "available": _KEPLER_AVAILABLE,
        "load_error": _KEPLER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kepler_available",
            "kepler_memory_add",
            "kepler_memory_search",
        ],
    }


__all__ = [
    "is_kepler_available",
    "kepler_memory_add",
    "kepler_memory_search",
    "kepler_get_info",
]

if _KEPLER_AVAILABLE:
    _logger.info("kepler adapter configured")
else:
    _logger.debug("kepler adapter not configured")
