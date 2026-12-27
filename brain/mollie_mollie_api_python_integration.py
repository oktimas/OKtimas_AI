"""mollie/mollie-api-python integration for OKTIMAS.

mollie/mollie-api-python (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mollie/mollie-api-python

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MOLLIE_MOLLIE_API_PYTHON_URL',)
_MOLLIE_MOLLIE_API_PYTHON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MOLLIE_MOLLIE_API_PYTHON_ENDPOINT = _val
        break
_MOLLIE_MOLLIE_API_PYTHON_AVAILABLE = bool(_MOLLIE_MOLLIE_API_PYTHON_ENDPOINT)
_MOLLIE_MOLLIE_API_PYTHON_IMPORT_ERROR = None if _MOLLIE_MOLLIE_API_PYTHON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mollie/mollie-api-python adapter"
)


_logger = logging.getLogger("oktimas.mollie_mollie_api_python")


def is_mollie_mollie_api_python_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MOLLIE_MOLLIE_API_PYTHON_AVAILABLE


def mollie_mollie_api_python_memory_add(text: str, namespace: str = "mollie_mollie_api_python") -> str:
    """Store a note in the OKTIMAS memory layer under the mollie/mollie-api-python namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mollie_mollie_api_python_memory_search(query: str, namespace: str = "mollie_mollie_api_python", k: int = 3) -> list:
    """Search OKTIMAS memory for mollie/mollie-api-python notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mollie_mollie_api_python_get_info() -> dict:
    """Return mollie/mollie-api-python integration info for discovery/registry."""
    return {
        "name": "mollie/mollie-api-python",
        "repo": "https://github.com/mollie/mollie-api-python",
        "license": "unverified",
        "kind": "adapter",
        "available": _MOLLIE_MOLLIE_API_PYTHON_AVAILABLE,
        "load_error": _MOLLIE_MOLLIE_API_PYTHON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mollie_mollie_api_python_available",
            "mollie_mollie_api_python_memory_add",
            "mollie_mollie_api_python_memory_search",
        ],
    }


__all__ = [
    "is_mollie_mollie_api_python_available",
    "mollie_mollie_api_python_memory_add",
    "mollie_mollie_api_python_memory_search",
    "mollie_mollie_api_python_get_info",
]

if _MOLLIE_MOLLIE_API_PYTHON_AVAILABLE:
    _logger.info("mollie/mollie-api-python adapter configured")
else:
    _logger.debug("mollie/mollie-api-python adapter not configured")
