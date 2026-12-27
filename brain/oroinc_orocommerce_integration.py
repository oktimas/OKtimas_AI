"""oroinc/orocommerce integration for OKTIMAS.

oroinc/orocommerce (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/oroinc/orocommerce

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OROINC_OROCOMMERCE_URL',)
_OROINC_OROCOMMERCE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OROINC_OROCOMMERCE_ENDPOINT = _val
        break
_OROINC_OROCOMMERCE_AVAILABLE = bool(_OROINC_OROCOMMERCE_ENDPOINT)
_OROINC_OROCOMMERCE_IMPORT_ERROR = None if _OROINC_OROCOMMERCE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the oroinc/orocommerce adapter"
)


_logger = logging.getLogger("oktimas.oroinc_orocommerce")


def is_oroinc_orocommerce_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OROINC_OROCOMMERCE_AVAILABLE


def oroinc_orocommerce_memory_add(text: str, namespace: str = "oroinc_orocommerce") -> str:
    """Store a note in the OKTIMAS memory layer under the oroinc/orocommerce namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def oroinc_orocommerce_memory_search(query: str, namespace: str = "oroinc_orocommerce", k: int = 3) -> list:
    """Search OKTIMAS memory for oroinc/orocommerce notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def oroinc_orocommerce_get_info() -> dict:
    """Return oroinc/orocommerce integration info for discovery/registry."""
    return {
        "name": "oroinc/orocommerce",
        "repo": "https://github.com/oroinc/orocommerce",
        "license": "unverified",
        "kind": "adapter",
        "available": _OROINC_OROCOMMERCE_AVAILABLE,
        "load_error": _OROINC_OROCOMMERCE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_oroinc_orocommerce_available",
            "oroinc_orocommerce_memory_add",
            "oroinc_orocommerce_memory_search",
        ],
    }


__all__ = [
    "is_oroinc_orocommerce_available",
    "oroinc_orocommerce_memory_add",
    "oroinc_orocommerce_memory_search",
    "oroinc_orocommerce_get_info",
]

if _OROINC_OROCOMMERCE_AVAILABLE:
    _logger.info("oroinc/orocommerce adapter configured")
else:
    _logger.debug("oroinc/orocommerce adapter not configured")
