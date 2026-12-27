"""Kilo Code integration for OKTIMAS.

Kilo Code (unverified) [456] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Kilo-Org/kilocode

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_KILOCODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KILOCODE_ENDPOINT = _val
        break
_KILOCODE_AVAILABLE = bool(_KILOCODE_ENDPOINT)
_KILOCODE_IMPORT_ERROR = None if _KILOCODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Kilo Code adapter"
)


_logger = logging.getLogger("oktimas.kilocode")


def is_kilocode_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KILOCODE_AVAILABLE


def kilocode_memory_add(text: str, namespace: str = "kilocode") -> str:
    """Store a note in the OKTIMAS memory layer under the Kilo Code namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kilocode_memory_search(query: str, namespace: str = "kilocode", k: int = 3) -> list:
    """Search OKTIMAS memory for Kilo Code notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kilocode_get_info() -> dict:
    """Return Kilo Code integration info for discovery/registry."""
    return {
        "name": "Kilo Code",
        "repo": "https://github.com/Kilo-Org/kilocode",
        "license": "unverified",
        "kind": "adapter",
        "available": _KILOCODE_AVAILABLE,
        "load_error": _KILOCODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kilocode_available",
            "kilocode_memory_add",
            "kilocode_memory_search",
        ],
    }


__all__ = [
    "is_kilocode_available",
    "kilocode_memory_add",
    "kilocode_memory_search",
    "kilocode_get_info",
]

if _KILOCODE_AVAILABLE:
    _logger.info("Kilo Code adapter configured")
else:
    _logger.debug("Kilo Code adapter not configured")
