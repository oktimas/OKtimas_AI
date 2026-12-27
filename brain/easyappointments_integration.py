"""Easy!Appointments integration for OKTIMAS.

Easy!Appointments (unverified) [739] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/alextselegidis/easyappointments

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_EASYAPPOINTMENTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EASYAPPOINTMENTS_ENDPOINT = _val
        break
_EASYAPPOINTMENTS_AVAILABLE = bool(_EASYAPPOINTMENTS_ENDPOINT)
_EASYAPPOINTMENTS_IMPORT_ERROR = None if _EASYAPPOINTMENTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Easy!Appointments adapter"
)


_logger = logging.getLogger("oktimas.easyappointments")


def is_easyappointments_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EASYAPPOINTMENTS_AVAILABLE


def easyappointments_memory_add(text: str, namespace: str = "easyappointments") -> str:
    """Store a note in the OKTIMAS memory layer under the Easy!Appointments namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def easyappointments_memory_search(query: str, namespace: str = "easyappointments", k: int = 3) -> list:
    """Search OKTIMAS memory for Easy!Appointments notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def easyappointments_get_info() -> dict:
    """Return Easy!Appointments integration info for discovery/registry."""
    return {
        "name": "Easy!Appointments",
        "repo": "https://github.com/alextselegidis/easyappointments",
        "license": "unverified",
        "kind": "adapter",
        "available": _EASYAPPOINTMENTS_AVAILABLE,
        "load_error": _EASYAPPOINTMENTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_easyappointments_available",
            "easyappointments_memory_add",
            "easyappointments_memory_search",
        ],
    }


__all__ = [
    "is_easyappointments_available",
    "easyappointments_memory_add",
    "easyappointments_memory_search",
    "easyappointments_get_info",
]

if _EASYAPPOINTMENTS_AVAILABLE:
    _logger.info("Easy!Appointments adapter configured")
else:
    _logger.debug("Easy!Appointments adapter not configured")
