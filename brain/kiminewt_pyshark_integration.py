"""KimiNewt/pyshark integration for OKTIMAS.

KimiNewt/pyshark (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/KimiNewt/pyshark

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KIMINEWT_PYSHARK_URL',)
_KIMINEWT_PYSHARK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KIMINEWT_PYSHARK_ENDPOINT = _val
        break
_KIMINEWT_PYSHARK_AVAILABLE = bool(_KIMINEWT_PYSHARK_ENDPOINT)
_KIMINEWT_PYSHARK_IMPORT_ERROR = None if _KIMINEWT_PYSHARK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the KimiNewt/pyshark adapter"
)


_logger = logging.getLogger("oktimas.kiminewt_pyshark")


def is_kiminewt_pyshark_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KIMINEWT_PYSHARK_AVAILABLE


def kiminewt_pyshark_memory_add(text: str, namespace: str = "kiminewt_pyshark") -> str:
    """Store a note in the OKTIMAS memory layer under the KimiNewt/pyshark namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kiminewt_pyshark_memory_search(query: str, namespace: str = "kiminewt_pyshark", k: int = 3) -> list:
    """Search OKTIMAS memory for KimiNewt/pyshark notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kiminewt_pyshark_get_info() -> dict:
    """Return KimiNewt/pyshark integration info for discovery/registry."""
    return {
        "name": "KimiNewt/pyshark",
        "repo": "https://github.com/KimiNewt/pyshark",
        "license": "unverified",
        "kind": "adapter",
        "available": _KIMINEWT_PYSHARK_AVAILABLE,
        "load_error": _KIMINEWT_PYSHARK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kiminewt_pyshark_available",
            "kiminewt_pyshark_memory_add",
            "kiminewt_pyshark_memory_search",
        ],
    }


__all__ = [
    "is_kiminewt_pyshark_available",
    "kiminewt_pyshark_memory_add",
    "kiminewt_pyshark_memory_search",
    "kiminewt_pyshark_get_info",
]

if _KIMINEWT_PYSHARK_AVAILABLE:
    _logger.info("KimiNewt/pyshark adapter configured")
else:
    _logger.debug("KimiNewt/pyshark adapter not configured")
