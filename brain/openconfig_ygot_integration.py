"""openconfig/ygot integration for OKTIMAS.

openconfig/ygot (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openconfig/ygot

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENCONFIG_YGOT_URL',)
_OPENCONFIG_YGOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENCONFIG_YGOT_ENDPOINT = _val
        break
_OPENCONFIG_YGOT_AVAILABLE = bool(_OPENCONFIG_YGOT_ENDPOINT)
_OPENCONFIG_YGOT_IMPORT_ERROR = None if _OPENCONFIG_YGOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openconfig/ygot adapter"
)


_logger = logging.getLogger("oktimas.openconfig_ygot")


def is_openconfig_ygot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENCONFIG_YGOT_AVAILABLE


def openconfig_ygot_memory_add(text: str, namespace: str = "openconfig_ygot") -> str:
    """Store a note in the OKTIMAS memory layer under the openconfig/ygot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openconfig_ygot_memory_search(query: str, namespace: str = "openconfig_ygot", k: int = 3) -> list:
    """Search OKTIMAS memory for openconfig/ygot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openconfig_ygot_get_info() -> dict:
    """Return openconfig/ygot integration info for discovery/registry."""
    return {
        "name": "openconfig/ygot",
        "repo": "https://github.com/openconfig/ygot",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENCONFIG_YGOT_AVAILABLE,
        "load_error": _OPENCONFIG_YGOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openconfig_ygot_available",
            "openconfig_ygot_memory_add",
            "openconfig_ygot_memory_search",
        ],
    }


__all__ = [
    "is_openconfig_ygot_available",
    "openconfig_ygot_memory_add",
    "openconfig_ygot_memory_search",
    "openconfig_ygot_get_info",
]

if _OPENCONFIG_YGOT_AVAILABLE:
    _logger.info("openconfig/ygot adapter configured")
else:
    _logger.debug("openconfig/ygot adapter not configured")
