"""meditohq/medito-app integration for OKTIMAS.

meditohq/medito-app (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/meditohq/medito-app

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MEDITOHQ_MEDITO_APP_URL',)
_MEDITOHQ_MEDITO_APP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MEDITOHQ_MEDITO_APP_ENDPOINT = _val
        break
_MEDITOHQ_MEDITO_APP_AVAILABLE = bool(_MEDITOHQ_MEDITO_APP_ENDPOINT)
_MEDITOHQ_MEDITO_APP_IMPORT_ERROR = None if _MEDITOHQ_MEDITO_APP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the meditohq/medito-app adapter"
)


_logger = logging.getLogger("oktimas.meditohq_medito_app")


def is_meditohq_medito_app_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MEDITOHQ_MEDITO_APP_AVAILABLE


def meditohq_medito_app_memory_add(text: str, namespace: str = "meditohq_medito_app") -> str:
    """Store a note in the OKTIMAS memory layer under the meditohq/medito-app namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def meditohq_medito_app_memory_search(query: str, namespace: str = "meditohq_medito_app", k: int = 3) -> list:
    """Search OKTIMAS memory for meditohq/medito-app notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def meditohq_medito_app_get_info() -> dict:
    """Return meditohq/medito-app integration info for discovery/registry."""
    return {
        "name": "meditohq/medito-app",
        "repo": "https://github.com/meditohq/medito-app",
        "license": "unverified",
        "kind": "adapter",
        "available": _MEDITOHQ_MEDITO_APP_AVAILABLE,
        "load_error": _MEDITOHQ_MEDITO_APP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_meditohq_medito_app_available",
            "meditohq_medito_app_memory_add",
            "meditohq_medito_app_memory_search",
        ],
    }


__all__ = [
    "is_meditohq_medito_app_available",
    "meditohq_medito_app_memory_add",
    "meditohq_medito_app_memory_search",
    "meditohq_medito_app_get_info",
]

if _MEDITOHQ_MEDITO_APP_AVAILABLE:
    _logger.info("meditohq/medito-app adapter configured")
else:
    _logger.debug("meditohq/medito-app adapter not configured")
