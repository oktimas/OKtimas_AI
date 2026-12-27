"""islamic-network/api.aladhan.com integration for OKTIMAS.

islamic-network/api.aladhan.com (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/islamic-network/api.aladhan.com

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ISLAMIC_NETWORK_API_ALADHAN_COM_URL',)
_ISLAMIC_NETWORK_API_ALADHAN_COM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ISLAMIC_NETWORK_API_ALADHAN_COM_ENDPOINT = _val
        break
_ISLAMIC_NETWORK_API_ALADHAN_COM_AVAILABLE = bool(_ISLAMIC_NETWORK_API_ALADHAN_COM_ENDPOINT)
_ISLAMIC_NETWORK_API_ALADHAN_COM_IMPORT_ERROR = None if _ISLAMIC_NETWORK_API_ALADHAN_COM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the islamic-network/api.aladhan.com adapter"
)


_logger = logging.getLogger("oktimas.islamic_network_api_aladhan_com")


def is_islamic_network_api_aladhan_com_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ISLAMIC_NETWORK_API_ALADHAN_COM_AVAILABLE


def islamic_network_api_aladhan_com_memory_add(text: str, namespace: str = "islamic_network_api_aladhan_com") -> str:
    """Store a note in the OKTIMAS memory layer under the islamic-network/api.aladhan.com namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def islamic_network_api_aladhan_com_memory_search(query: str, namespace: str = "islamic_network_api_aladhan_com", k: int = 3) -> list:
    """Search OKTIMAS memory for islamic-network/api.aladhan.com notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def islamic_network_api_aladhan_com_get_info() -> dict:
    """Return islamic-network/api.aladhan.com integration info for discovery/registry."""
    return {
        "name": "islamic-network/api.aladhan.com",
        "repo": "https://github.com/islamic-network/api.aladhan.com",
        "license": "unverified",
        "kind": "adapter",
        "available": _ISLAMIC_NETWORK_API_ALADHAN_COM_AVAILABLE,
        "load_error": _ISLAMIC_NETWORK_API_ALADHAN_COM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_islamic_network_api_aladhan_com_available",
            "islamic_network_api_aladhan_com_memory_add",
            "islamic_network_api_aladhan_com_memory_search",
        ],
    }


__all__ = [
    "is_islamic_network_api_aladhan_com_available",
    "islamic_network_api_aladhan_com_memory_add",
    "islamic_network_api_aladhan_com_memory_search",
    "islamic_network_api_aladhan_com_get_info",
]

if _ISLAMIC_NETWORK_API_ALADHAN_COM_AVAILABLE:
    _logger.info("islamic-network/api.aladhan.com adapter configured")
else:
    _logger.debug("islamic-network/api.aladhan.com adapter not configured")
