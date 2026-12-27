"""baresip/baresip integration for OKTIMAS.

baresip/baresip (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/baresip/baresip

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BARESIP_BARESIP_URL',)
_BARESIP_BARESIP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BARESIP_BARESIP_ENDPOINT = _val
        break
_BARESIP_BARESIP_AVAILABLE = bool(_BARESIP_BARESIP_ENDPOINT)
_BARESIP_BARESIP_IMPORT_ERROR = None if _BARESIP_BARESIP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the baresip/baresip adapter"
)


_logger = logging.getLogger("oktimas.baresip_baresip")


def is_baresip_baresip_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BARESIP_BARESIP_AVAILABLE


def baresip_baresip_memory_add(text: str, namespace: str = "baresip_baresip") -> str:
    """Store a note in the OKTIMAS memory layer under the baresip/baresip namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def baresip_baresip_memory_search(query: str, namespace: str = "baresip_baresip", k: int = 3) -> list:
    """Search OKTIMAS memory for baresip/baresip notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def baresip_baresip_get_info() -> dict:
    """Return baresip/baresip integration info for discovery/registry."""
    return {
        "name": "baresip/baresip",
        "repo": "https://github.com/baresip/baresip",
        "license": "unverified",
        "kind": "adapter",
        "available": _BARESIP_BARESIP_AVAILABLE,
        "load_error": _BARESIP_BARESIP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_baresip_baresip_available",
            "baresip_baresip_memory_add",
            "baresip_baresip_memory_search",
        ],
    }


__all__ = [
    "is_baresip_baresip_available",
    "baresip_baresip_memory_add",
    "baresip_baresip_memory_search",
    "baresip_baresip_get_info",
]

if _BARESIP_BARESIP_AVAILABLE:
    _logger.info("baresip/baresip adapter configured")
else:
    _logger.debug("baresip/baresip adapter not configured")
