"""Adyen/adyen-python-api-library integration for OKTIMAS.

Adyen/adyen-python-api-library (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Adyen/adyen-python-api-library

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ADYEN_ADYEN_PYTHON_API_LIBRARY_URL',)
_ADYEN_ADYEN_PYTHON_API_LIBRARY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ADYEN_ADYEN_PYTHON_API_LIBRARY_ENDPOINT = _val
        break
_ADYEN_ADYEN_PYTHON_API_LIBRARY_AVAILABLE = bool(_ADYEN_ADYEN_PYTHON_API_LIBRARY_ENDPOINT)
_ADYEN_ADYEN_PYTHON_API_LIBRARY_IMPORT_ERROR = None if _ADYEN_ADYEN_PYTHON_API_LIBRARY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Adyen/adyen-python-api-library adapter"
)


_logger = logging.getLogger("oktimas.adyen_adyen_python_api_library")


def is_adyen_adyen_python_api_library_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ADYEN_ADYEN_PYTHON_API_LIBRARY_AVAILABLE


def adyen_adyen_python_api_library_memory_add(text: str, namespace: str = "adyen_adyen_python_api_library") -> str:
    """Store a note in the OKTIMAS memory layer under the Adyen/adyen-python-api-library namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def adyen_adyen_python_api_library_memory_search(query: str, namespace: str = "adyen_adyen_python_api_library", k: int = 3) -> list:
    """Search OKTIMAS memory for Adyen/adyen-python-api-library notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def adyen_adyen_python_api_library_get_info() -> dict:
    """Return Adyen/adyen-python-api-library integration info for discovery/registry."""
    return {
        "name": "Adyen/adyen-python-api-library",
        "repo": "https://github.com/Adyen/adyen-python-api-library",
        "license": "unverified",
        "kind": "adapter",
        "available": _ADYEN_ADYEN_PYTHON_API_LIBRARY_AVAILABLE,
        "load_error": _ADYEN_ADYEN_PYTHON_API_LIBRARY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_adyen_adyen_python_api_library_available",
            "adyen_adyen_python_api_library_memory_add",
            "adyen_adyen_python_api_library_memory_search",
        ],
    }


__all__ = [
    "is_adyen_adyen_python_api_library_available",
    "adyen_adyen_python_api_library_memory_add",
    "adyen_adyen_python_api_library_memory_search",
    "adyen_adyen_python_api_library_get_info",
]

if _ADYEN_ADYEN_PYTHON_API_LIBRARY_AVAILABLE:
    _logger.info("Adyen/adyen-python-api-library adapter configured")
else:
    _logger.debug("Adyen/adyen-python-api-library adapter not configured")
