"""openconfig/gnmic integration for OKTIMAS.

openconfig/gnmic (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openconfig/gnmic

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENCONFIG_GNMIC_URL',)
_OPENCONFIG_GNMIC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENCONFIG_GNMIC_ENDPOINT = _val
        break
_OPENCONFIG_GNMIC_AVAILABLE = bool(_OPENCONFIG_GNMIC_ENDPOINT)
_OPENCONFIG_GNMIC_IMPORT_ERROR = None if _OPENCONFIG_GNMIC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openconfig/gnmic adapter"
)


_logger = logging.getLogger("oktimas.openconfig_gnmic")


def is_openconfig_gnmic_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENCONFIG_GNMIC_AVAILABLE


def openconfig_gnmic_memory_add(text: str, namespace: str = "openconfig_gnmic") -> str:
    """Store a note in the OKTIMAS memory layer under the openconfig/gnmic namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openconfig_gnmic_memory_search(query: str, namespace: str = "openconfig_gnmic", k: int = 3) -> list:
    """Search OKTIMAS memory for openconfig/gnmic notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openconfig_gnmic_get_info() -> dict:
    """Return openconfig/gnmic integration info for discovery/registry."""
    return {
        "name": "openconfig/gnmic",
        "repo": "https://github.com/openconfig/gnmic",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENCONFIG_GNMIC_AVAILABLE,
        "load_error": _OPENCONFIG_GNMIC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openconfig_gnmic_available",
            "openconfig_gnmic_memory_add",
            "openconfig_gnmic_memory_search",
        ],
    }


__all__ = [
    "is_openconfig_gnmic_available",
    "openconfig_gnmic_memory_add",
    "openconfig_gnmic_memory_search",
    "openconfig_gnmic_get_info",
]

if _OPENCONFIG_GNMIC_AVAILABLE:
    _logger.info("openconfig/gnmic adapter configured")
else:
    _logger.debug("openconfig/gnmic adapter not configured")
