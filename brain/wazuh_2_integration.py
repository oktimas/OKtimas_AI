"""wazuh integration for OKTIMAS.

wazuh (unverified) [1598] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wazuh/wazuh

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_WAZUH_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WAZUH_2_ENDPOINT = _val
        break
_WAZUH_2_AVAILABLE = bool(_WAZUH_2_ENDPOINT)
_WAZUH_2_IMPORT_ERROR = None if _WAZUH_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the wazuh adapter"
)


_logger = logging.getLogger("oktimas.wazuh_2")


def is_wazuh_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WAZUH_2_AVAILABLE


def wazuh_2_memory_add(text: str, namespace: str = "wazuh_2") -> str:
    """Store a note in the OKTIMAS memory layer under the wazuh namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wazuh_2_memory_search(query: str, namespace: str = "wazuh_2", k: int = 3) -> list:
    """Search OKTIMAS memory for wazuh notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wazuh_2_get_info() -> dict:
    """Return wazuh integration info for discovery/registry."""
    return {
        "name": "wazuh",
        "repo": "https://github.com/wazuh/wazuh",
        "license": "unverified",
        "kind": "adapter",
        "available": _WAZUH_2_AVAILABLE,
        "load_error": _WAZUH_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wazuh_2_available",
            "wazuh_2_memory_add",
            "wazuh_2_memory_search",
        ],
    }


__all__ = [
    "is_wazuh_2_available",
    "wazuh_2_memory_add",
    "wazuh_2_memory_search",
    "wazuh_2_get_info",
]

if _WAZUH_2_AVAILABLE:
    _logger.info("wazuh adapter configured")
else:
    _logger.debug("wazuh adapter not configured")
