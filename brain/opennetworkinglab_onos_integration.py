"""opennetworkinglab/onos integration for OKTIMAS.

opennetworkinglab/onos (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/opennetworkinglab/onos

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENNETWORKINGLAB_ONOS_URL',)
_OPENNETWORKINGLAB_ONOS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENNETWORKINGLAB_ONOS_ENDPOINT = _val
        break
_OPENNETWORKINGLAB_ONOS_AVAILABLE = bool(_OPENNETWORKINGLAB_ONOS_ENDPOINT)
_OPENNETWORKINGLAB_ONOS_IMPORT_ERROR = None if _OPENNETWORKINGLAB_ONOS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the opennetworkinglab/onos adapter"
)


_logger = logging.getLogger("oktimas.opennetworkinglab_onos")


def is_opennetworkinglab_onos_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENNETWORKINGLAB_ONOS_AVAILABLE


def opennetworkinglab_onos_memory_add(text: str, namespace: str = "opennetworkinglab_onos") -> str:
    """Store a note in the OKTIMAS memory layer under the opennetworkinglab/onos namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opennetworkinglab_onos_memory_search(query: str, namespace: str = "opennetworkinglab_onos", k: int = 3) -> list:
    """Search OKTIMAS memory for opennetworkinglab/onos notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opennetworkinglab_onos_get_info() -> dict:
    """Return opennetworkinglab/onos integration info for discovery/registry."""
    return {
        "name": "opennetworkinglab/onos",
        "repo": "https://github.com/opennetworkinglab/onos",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENNETWORKINGLAB_ONOS_AVAILABLE,
        "load_error": _OPENNETWORKINGLAB_ONOS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opennetworkinglab_onos_available",
            "opennetworkinglab_onos_memory_add",
            "opennetworkinglab_onos_memory_search",
        ],
    }


__all__ = [
    "is_opennetworkinglab_onos_available",
    "opennetworkinglab_onos_memory_add",
    "opennetworkinglab_onos_memory_search",
    "opennetworkinglab_onos_get_info",
]

if _OPENNETWORKINGLAB_ONOS_AVAILABLE:
    _logger.info("opennetworkinglab/onos adapter configured")
else:
    _logger.debug("opennetworkinglab/onos adapter not configured")
