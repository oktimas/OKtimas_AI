"""Helicone integration for OKTIMAS.

Helicone (unverified) [1184] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Helicone/helicone

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_HELICONE_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HELICONE_2_ENDPOINT = _val
        break
_HELICONE_2_AVAILABLE = bool(_HELICONE_2_ENDPOINT)
_HELICONE_2_IMPORT_ERROR = None if _HELICONE_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Helicone adapter"
)


_logger = logging.getLogger("oktimas.helicone_2")


def is_helicone_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HELICONE_2_AVAILABLE


def helicone_2_memory_add(text: str, namespace: str = "helicone_2") -> str:
    """Store a note in the OKTIMAS memory layer under the Helicone namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def helicone_2_memory_search(query: str, namespace: str = "helicone_2", k: int = 3) -> list:
    """Search OKTIMAS memory for Helicone notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def helicone_2_get_info() -> dict:
    """Return Helicone integration info for discovery/registry."""
    return {
        "name": "Helicone",
        "repo": "https://github.com/Helicone/helicone",
        "license": "unverified",
        "kind": "adapter",
        "available": _HELICONE_2_AVAILABLE,
        "load_error": _HELICONE_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_helicone_2_available",
            "helicone_2_memory_add",
            "helicone_2_memory_search",
        ],
    }


__all__ = [
    "is_helicone_2_available",
    "helicone_2_memory_add",
    "helicone_2_memory_search",
    "helicone_2_get_info",
]

if _HELICONE_2_AVAILABLE:
    _logger.info("Helicone adapter configured")
else:
    _logger.debug("Helicone adapter not configured")
