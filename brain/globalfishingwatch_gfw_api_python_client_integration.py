"""GlobalFishingWatch/gfw-api-python-client integration for OKTIMAS.

GlobalFishingWatch/gfw-api-python-client (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/globalfishingwatch/gfw-api-python-client

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GLOBALFISHINGWATCH_GFW_API_PYTHON_CLIENT_URL',)
_GLOBALFISHINGWATCH_GFW_API_PYTHON_CLIENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GLOBALFISHINGWATCH_GFW_API_PYTHON_CLIENT_ENDPOINT = _val
        break
_GLOBALFISHINGWATCH_GFW_API_PYTHON_CLIENT_AVAILABLE = bool(_GLOBALFISHINGWATCH_GFW_API_PYTHON_CLIENT_ENDPOINT)
_GLOBALFISHINGWATCH_GFW_API_PYTHON_CLIENT_IMPORT_ERROR = None if _GLOBALFISHINGWATCH_GFW_API_PYTHON_CLIENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GlobalFishingWatch/gfw-api-python-client adapter"
)


_logger = logging.getLogger("oktimas.globalfishingwatch_gfw_api_python_client")


def is_globalfishingwatch_gfw_api_python_client_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GLOBALFISHINGWATCH_GFW_API_PYTHON_CLIENT_AVAILABLE


def globalfishingwatch_gfw_api_python_client_memory_add(text: str, namespace: str = "globalfishingwatch_gfw_api_python_client") -> str:
    """Store a note in the OKTIMAS memory layer under the GlobalFishingWatch/gfw-api-python-client namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def globalfishingwatch_gfw_api_python_client_memory_search(query: str, namespace: str = "globalfishingwatch_gfw_api_python_client", k: int = 3) -> list:
    """Search OKTIMAS memory for GlobalFishingWatch/gfw-api-python-client notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def globalfishingwatch_gfw_api_python_client_get_info() -> dict:
    """Return GlobalFishingWatch/gfw-api-python-client integration info for discovery/registry."""
    return {
        "name": "GlobalFishingWatch/gfw-api-python-client",
        "repo": "https://github.com/globalfishingwatch/gfw-api-python-client",
        "license": "unverified",
        "kind": "adapter",
        "available": _GLOBALFISHINGWATCH_GFW_API_PYTHON_CLIENT_AVAILABLE,
        "load_error": _GLOBALFISHINGWATCH_GFW_API_PYTHON_CLIENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_globalfishingwatch_gfw_api_python_client_available",
            "globalfishingwatch_gfw_api_python_client_memory_add",
            "globalfishingwatch_gfw_api_python_client_memory_search",
        ],
    }


__all__ = [
    "is_globalfishingwatch_gfw_api_python_client_available",
    "globalfishingwatch_gfw_api_python_client_memory_add",
    "globalfishingwatch_gfw_api_python_client_memory_search",
    "globalfishingwatch_gfw_api_python_client_get_info",
]

if _GLOBALFISHINGWATCH_GFW_API_PYTHON_CLIENT_AVAILABLE:
    _logger.info("GlobalFishingWatch/gfw-api-python-client adapter configured")
else:
    _logger.debug("GlobalFishingWatch/gfw-api-python-client adapter not configured")
