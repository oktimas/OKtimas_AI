"""Wireshark integration for OKTIMAS.

Wireshark (unverified) [448] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wireshark/wireshark

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_WIRESHARK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WIRESHARK_ENDPOINT = _val
        break
_WIRESHARK_AVAILABLE = bool(_WIRESHARK_ENDPOINT)
_WIRESHARK_IMPORT_ERROR = None if _WIRESHARK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Wireshark adapter"
)


_logger = logging.getLogger("oktimas.wireshark")


def is_wireshark_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WIRESHARK_AVAILABLE


def wireshark_memory_add(text: str, namespace: str = "wireshark") -> str:
    """Store a note in the OKTIMAS memory layer under the Wireshark namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wireshark_memory_search(query: str, namespace: str = "wireshark", k: int = 3) -> list:
    """Search OKTIMAS memory for Wireshark notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wireshark_get_info() -> dict:
    """Return Wireshark integration info for discovery/registry."""
    return {
        "name": "Wireshark",
        "repo": "https://github.com/wireshark/wireshark",
        "license": "unverified",
        "kind": "adapter",
        "available": _WIRESHARK_AVAILABLE,
        "load_error": _WIRESHARK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wireshark_available",
            "wireshark_memory_add",
            "wireshark_memory_search",
        ],
    }


__all__ = [
    "is_wireshark_available",
    "wireshark_memory_add",
    "wireshark_memory_search",
    "wireshark_get_info",
]

if _WIRESHARK_AVAILABLE:
    _logger.info("Wireshark adapter configured")
else:
    _logger.debug("Wireshark adapter not configured")
