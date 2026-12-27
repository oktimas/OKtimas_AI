"""Vosk integration for OKTIMAS.

Vosk (Apache Software License) [714] — optional Python package bridge with OKTIMAS memory.
https://github.com/alphacep/vosk-api

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_VOSK_API_AVAILABLE = False
_VOSK_API_IMPORT_ERROR = None
try:
    import vosk  # type: ignore
    _VOSK_API_AVAILABLE = True
    _VOSK_API_IMPORT_ERROR = None
except BaseException as exc:
    _VOSK_API_AVAILABLE = False
    _VOSK_API_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.vosk_api")
_ENV_REQUIRED = ()


def is_vosk_api_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _VOSK_API_AVAILABLE


def vosk_api_memory_add(text: str, namespace: str = "vosk_api") -> str:
    """Store a note in the OKTIMAS memory layer under the Vosk namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vosk_api_memory_search(query: str, namespace: str = "vosk_api", k: int = 3) -> list:
    """Search OKTIMAS memory for Vosk notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vosk_api_get_info() -> dict:
    """Return Vosk integration info for discovery/registry."""
    info = {
        "name": "Vosk",
        "repo": "https://github.com/alphacep/vosk-api",
        "license": "Apache Software License",
        "package": "vosk",
        "available": _VOSK_API_AVAILABLE,
        "load_error": _VOSK_API_IMPORT_ERROR,
        "capabilities": [
            "is_vosk_api_available",
            "vosk_api_memory_add",
            "vosk_api_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_vosk_api_available",
    "vosk_api_memory_add",
    "vosk_api_memory_search",
    "vosk_api_get_info",
]

if _VOSK_API_AVAILABLE:
    _logger.info("Vosk integration loaded")
else:
    _logger.debug("Vosk not available - no-op bridge")
