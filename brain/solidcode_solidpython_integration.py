"""SolidCode/SolidPython integration for OKTIMAS.

SolidCode/SolidPython (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/SolidCode/SolidPython

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SOLIDCODE_SOLIDPYTHON_URL',)
_SOLIDCODE_SOLIDPYTHON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SOLIDCODE_SOLIDPYTHON_ENDPOINT = _val
        break
_SOLIDCODE_SOLIDPYTHON_AVAILABLE = bool(_SOLIDCODE_SOLIDPYTHON_ENDPOINT)
_SOLIDCODE_SOLIDPYTHON_IMPORT_ERROR = None if _SOLIDCODE_SOLIDPYTHON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SolidCode/SolidPython adapter"
)


_logger = logging.getLogger("oktimas.solidcode_solidpython")


def is_solidcode_solidpython_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SOLIDCODE_SOLIDPYTHON_AVAILABLE


def solidcode_solidpython_memory_add(text: str, namespace: str = "solidcode_solidpython") -> str:
    """Store a note in the OKTIMAS memory layer under the SolidCode/SolidPython namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def solidcode_solidpython_memory_search(query: str, namespace: str = "solidcode_solidpython", k: int = 3) -> list:
    """Search OKTIMAS memory for SolidCode/SolidPython notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def solidcode_solidpython_get_info() -> dict:
    """Return SolidCode/SolidPython integration info for discovery/registry."""
    return {
        "name": "SolidCode/SolidPython",
        "repo": "https://github.com/SolidCode/SolidPython",
        "license": "unverified",
        "kind": "adapter",
        "available": _SOLIDCODE_SOLIDPYTHON_AVAILABLE,
        "load_error": _SOLIDCODE_SOLIDPYTHON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_solidcode_solidpython_available",
            "solidcode_solidpython_memory_add",
            "solidcode_solidpython_memory_search",
        ],
    }


__all__ = [
    "is_solidcode_solidpython_available",
    "solidcode_solidpython_memory_add",
    "solidcode_solidpython_memory_search",
    "solidcode_solidpython_get_info",
]

if _SOLIDCODE_SOLIDPYTHON_AVAILABLE:
    _logger.info("SolidCode/SolidPython adapter configured")
else:
    _logger.debug("SolidCode/SolidPython adapter not configured")
