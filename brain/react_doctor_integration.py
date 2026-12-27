"""react-doctor integration for OKTIMAS.

react-doctor (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/millionco/react-doctor

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REACT_DOCTOR_URL',)
_REACT_DOCTOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REACT_DOCTOR_ENDPOINT = _val
        break
_REACT_DOCTOR_AVAILABLE = bool(_REACT_DOCTOR_ENDPOINT)
_REACT_DOCTOR_IMPORT_ERROR = None if _REACT_DOCTOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the react-doctor adapter"
)


_logger = logging.getLogger("oktimas.react_doctor")


def is_react_doctor_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REACT_DOCTOR_AVAILABLE


def react_doctor_memory_add(text: str, namespace: str = "react_doctor") -> str:
    """Store a note in the OKTIMAS memory layer under the react-doctor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def react_doctor_memory_search(query: str, namespace: str = "react_doctor", k: int = 3) -> list:
    """Search OKTIMAS memory for react-doctor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def react_doctor_get_info() -> dict:
    """Return react-doctor integration info for discovery/registry."""
    return {
        "name": "react-doctor",
        "repo": "https://github.com/millionco/react-doctor",
        "license": "unverified",
        "kind": "adapter",
        "available": _REACT_DOCTOR_AVAILABLE,
        "load_error": _REACT_DOCTOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_react_doctor_available",
            "react_doctor_memory_add",
            "react_doctor_memory_search",
        ],
    }


__all__ = [
    "is_react_doctor_available",
    "react_doctor_memory_add",
    "react_doctor_memory_search",
    "react_doctor_get_info",
]

if _REACT_DOCTOR_AVAILABLE:
    _logger.info("react-doctor adapter configured")
else:
    _logger.debug("react-doctor adapter not configured")
