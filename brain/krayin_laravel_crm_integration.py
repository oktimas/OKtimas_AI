"""krayin/laravel-crm integration for OKTIMAS.

krayin/laravel-crm (license unverified) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/krayin/laravel-crm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KRAYIN_LARAVEL_CRM_URL',)
_KRAYIN_LARAVEL_CRM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KRAYIN_LARAVEL_CRM_ENDPOINT = _val
        break
_KRAYIN_LARAVEL_CRM_AVAILABLE = bool(_KRAYIN_LARAVEL_CRM_ENDPOINT)
_KRAYIN_LARAVEL_CRM_IMPORT_ERROR = None if _KRAYIN_LARAVEL_CRM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the krayin/laravel-crm adapter"
)


_logger = logging.getLogger("oktimas.krayin_laravel_crm")


def is_krayin_laravel_crm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KRAYIN_LARAVEL_CRM_AVAILABLE


def krayin_laravel_crm_memory_add(text: str, namespace: str = "krayin_laravel_crm") -> str:
    """Store a note in the OKTIMAS memory layer under the krayin/laravel-crm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def krayin_laravel_crm_memory_search(query: str, namespace: str = "krayin_laravel_crm", k: int = 3) -> list:
    """Search OKTIMAS memory for krayin/laravel-crm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def krayin_laravel_crm_get_info() -> dict:
    """Return krayin/laravel-crm integration info for discovery/registry."""
    return {
        "name": "krayin/laravel-crm",
        "repo": "https://github.com/krayin/laravel-crm",
        "license": "unverified",
        "kind": "adapter",
        "available": _KRAYIN_LARAVEL_CRM_AVAILABLE,
        "load_error": _KRAYIN_LARAVEL_CRM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_krayin_laravel_crm_available",
            "krayin_laravel_crm_memory_add",
            "krayin_laravel_crm_memory_search",
        ],
    }


__all__ = [
    "is_krayin_laravel_crm_available",
    "krayin_laravel_crm_memory_add",
    "krayin_laravel_crm_memory_search",
    "krayin_laravel_crm_get_info",
]

if _KRAYIN_LARAVEL_CRM_AVAILABLE:
    _logger.info("krayin/laravel-crm adapter configured")
else:
    _logger.debug("krayin/laravel-crm adapter not configured")
