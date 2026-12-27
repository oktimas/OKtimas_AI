"""react-bits integration for OKTIMAS.

react-bits (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/DavidHDev/react-bits

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REACT_BITS_URL',)
_REACT_BITS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REACT_BITS_ENDPOINT = _val
        break
_REACT_BITS_AVAILABLE = bool(_REACT_BITS_ENDPOINT)
_REACT_BITS_IMPORT_ERROR = None if _REACT_BITS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the react-bits adapter"
)


_logger = logging.getLogger("oktimas.react_bits")


def is_react_bits_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REACT_BITS_AVAILABLE


def react_bits_memory_add(text: str, namespace: str = "react_bits") -> str:
    """Store a note in the OKTIMAS memory layer under the react-bits namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def react_bits_memory_search(query: str, namespace: str = "react_bits", k: int = 3) -> list:
    """Search OKTIMAS memory for react-bits notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def react_bits_get_info() -> dict:
    """Return react-bits integration info for discovery/registry."""
    return {
        "name": "react-bits",
        "repo": "https://github.com/DavidHDev/react-bits",
        "license": "unverified",
        "kind": "adapter",
        "available": _REACT_BITS_AVAILABLE,
        "load_error": _REACT_BITS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_react_bits_available",
            "react_bits_memory_add",
            "react_bits_memory_search",
        ],
    }


__all__ = [
    "is_react_bits_available",
    "react_bits_memory_add",
    "react_bits_memory_search",
    "react_bits_get_info",
]

if _REACT_BITS_AVAILABLE:
    _logger.info("react-bits adapter configured")
else:
    _logger.debug("react-bits adapter not configured")
