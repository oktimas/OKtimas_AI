"""Zabbix integration for OKTIMAS.

Zabbix (unverified) [401] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zabbix/zabbix

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ZABBIX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZABBIX_ENDPOINT = _val
        break
_ZABBIX_AVAILABLE = bool(_ZABBIX_ENDPOINT)
_ZABBIX_IMPORT_ERROR = None if _ZABBIX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Zabbix adapter"
)


_logger = logging.getLogger("oktimas.zabbix")


def is_zabbix_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZABBIX_AVAILABLE


def zabbix_memory_add(text: str, namespace: str = "zabbix") -> str:
    """Store a note in the OKTIMAS memory layer under the Zabbix namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zabbix_memory_search(query: str, namespace: str = "zabbix", k: int = 3) -> list:
    """Search OKTIMAS memory for Zabbix notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zabbix_get_info() -> dict:
    """Return Zabbix integration info for discovery/registry."""
    return {
        "name": "Zabbix",
        "repo": "https://github.com/zabbix/zabbix",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZABBIX_AVAILABLE,
        "load_error": _ZABBIX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zabbix_available",
            "zabbix_memory_add",
            "zabbix_memory_search",
        ],
    }


__all__ = [
    "is_zabbix_available",
    "zabbix_memory_add",
    "zabbix_memory_search",
    "zabbix_get_info",
]

if _ZABBIX_AVAILABLE:
    _logger.info("Zabbix adapter configured")
else:
    _logger.debug("Zabbix adapter not configured")
