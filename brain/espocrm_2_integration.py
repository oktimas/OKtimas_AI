"""EspoCRM integration for OKTIMAS.

EspoCRM (unverified) [1208] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/espocrm/espocrm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ESPOCRM_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ESPOCRM_2_ENDPOINT = _val
        break
_ESPOCRM_2_AVAILABLE = bool(_ESPOCRM_2_ENDPOINT)
_ESPOCRM_2_IMPORT_ERROR = None if _ESPOCRM_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the EspoCRM adapter"
)


_logger = logging.getLogger("oktimas.espocrm_2")


def is_espocrm_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ESPOCRM_2_AVAILABLE


def espocrm_2_memory_add(text: str, namespace: str = "espocrm_2") -> str:
    """Store a note in the OKTIMAS memory layer under the EspoCRM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def espocrm_2_memory_search(query: str, namespace: str = "espocrm_2", k: int = 3) -> list:
    """Search OKTIMAS memory for EspoCRM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def espocrm_2_get_info() -> dict:
    """Return EspoCRM integration info for discovery/registry."""
    return {
        "name": "EspoCRM",
        "repo": "https://github.com/espocrm/espocrm",
        "license": "unverified",
        "kind": "adapter",
        "available": _ESPOCRM_2_AVAILABLE,
        "load_error": _ESPOCRM_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_espocrm_2_available",
            "espocrm_2_memory_add",
            "espocrm_2_memory_search",
        ],
    }


__all__ = [
    "is_espocrm_2_available",
    "espocrm_2_memory_add",
    "espocrm_2_memory_search",
    "espocrm_2_get_info",
]

if _ESPOCRM_2_AVAILABLE:
    _logger.info("EspoCRM adapter configured")
else:
    _logger.debug("EspoCRM adapter not configured")
