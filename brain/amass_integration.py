"""Amass integration for OKTIMAS.

Amass (unverified) [446] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/owasp-amass/amass

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_AMASS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AMASS_ENDPOINT = _val
        break
_AMASS_AVAILABLE = bool(_AMASS_ENDPOINT)
_AMASS_IMPORT_ERROR = None if _AMASS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Amass adapter"
)


_logger = logging.getLogger("oktimas.amass")


def is_amass_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AMASS_AVAILABLE


def amass_memory_add(text: str, namespace: str = "amass") -> str:
    """Store a note in the OKTIMAS memory layer under the Amass namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def amass_memory_search(query: str, namespace: str = "amass", k: int = 3) -> list:
    """Search OKTIMAS memory for Amass notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def amass_get_info() -> dict:
    """Return Amass integration info for discovery/registry."""
    return {
        "name": "Amass",
        "repo": "https://github.com/owasp-amass/amass",
        "license": "unverified",
        "kind": "adapter",
        "available": _AMASS_AVAILABLE,
        "load_error": _AMASS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_amass_available",
            "amass_memory_add",
            "amass_memory_search",
        ],
    }


__all__ = [
    "is_amass_available",
    "amass_memory_add",
    "amass_memory_search",
    "amass_get_info",
]

if _AMASS_AVAILABLE:
    _logger.info("Amass adapter configured")
else:
    _logger.debug("Amass adapter not configured")
