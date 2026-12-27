"""React Native integration for OKTIMAS.

React Native (unverified) [524] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/react/react-native

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_REACT_NATIVE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REACT_NATIVE_ENDPOINT = _val
        break
_REACT_NATIVE_AVAILABLE = bool(_REACT_NATIVE_ENDPOINT)
_REACT_NATIVE_IMPORT_ERROR = None if _REACT_NATIVE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the React Native adapter"
)


_logger = logging.getLogger("oktimas.react_native")


def is_react_native_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REACT_NATIVE_AVAILABLE


def react_native_memory_add(text: str, namespace: str = "react_native") -> str:
    """Store a note in the OKTIMAS memory layer under the React Native namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def react_native_memory_search(query: str, namespace: str = "react_native", k: int = 3) -> list:
    """Search OKTIMAS memory for React Native notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def react_native_get_info() -> dict:
    """Return React Native integration info for discovery/registry."""
    return {
        "name": "React Native",
        "repo": "https://github.com/react/react-native",
        "license": "unverified",
        "kind": "adapter",
        "available": _REACT_NATIVE_AVAILABLE,
        "load_error": _REACT_NATIVE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_react_native_available",
            "react_native_memory_add",
            "react_native_memory_search",
        ],
    }


__all__ = [
    "is_react_native_available",
    "react_native_memory_add",
    "react_native_memory_search",
    "react_native_get_info",
]

if _REACT_NATIVE_AVAILABLE:
    _logger.info("React Native adapter configured")
else:
    _logger.debug("React Native adapter not configured")
