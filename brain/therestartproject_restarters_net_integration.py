"""TheRestartProject/restarters.net integration for OKTIMAS.

TheRestartProject/restarters.net (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/TheRestartProject/restarters.net

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('THERESTARTPROJECT_RESTARTERS_NET_URL',)
_THERESTARTPROJECT_RESTARTERS_NET_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _THERESTARTPROJECT_RESTARTERS_NET_ENDPOINT = _val
        break
_THERESTARTPROJECT_RESTARTERS_NET_AVAILABLE = bool(_THERESTARTPROJECT_RESTARTERS_NET_ENDPOINT)
_THERESTARTPROJECT_RESTARTERS_NET_IMPORT_ERROR = None if _THERESTARTPROJECT_RESTARTERS_NET_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TheRestartProject/restarters.net adapter"
)


_logger = logging.getLogger("oktimas.therestartproject_restarters_net")


def is_therestartproject_restarters_net_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _THERESTARTPROJECT_RESTARTERS_NET_AVAILABLE


def therestartproject_restarters_net_memory_add(text: str, namespace: str = "therestartproject_restarters_net") -> str:
    """Store a note in the OKTIMAS memory layer under the TheRestartProject/restarters.net namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def therestartproject_restarters_net_memory_search(query: str, namespace: str = "therestartproject_restarters_net", k: int = 3) -> list:
    """Search OKTIMAS memory for TheRestartProject/restarters.net notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def therestartproject_restarters_net_get_info() -> dict:
    """Return TheRestartProject/restarters.net integration info for discovery/registry."""
    return {
        "name": "TheRestartProject/restarters.net",
        "repo": "https://github.com/TheRestartProject/restarters.net",
        "license": "unverified",
        "kind": "adapter",
        "available": _THERESTARTPROJECT_RESTARTERS_NET_AVAILABLE,
        "load_error": _THERESTARTPROJECT_RESTARTERS_NET_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_therestartproject_restarters_net_available",
            "therestartproject_restarters_net_memory_add",
            "therestartproject_restarters_net_memory_search",
        ],
    }


__all__ = [
    "is_therestartproject_restarters_net_available",
    "therestartproject_restarters_net_memory_add",
    "therestartproject_restarters_net_memory_search",
    "therestartproject_restarters_net_get_info",
]

if _THERESTARTPROJECT_RESTARTERS_NET_AVAILABLE:
    _logger.info("TheRestartProject/restarters.net adapter configured")
else:
    _logger.debug("TheRestartProject/restarters.net adapter not configured")
