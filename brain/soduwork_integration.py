"""SoduWork integration for OKTIMAS.

SoduWork (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mdiri-ai/soduwork

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SODUWORK_URL',)
_SODUWORK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SODUWORK_ENDPOINT = _val
        break
_SODUWORK_AVAILABLE = bool(_SODUWORK_ENDPOINT)
_SODUWORK_IMPORT_ERROR = None if _SODUWORK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SoduWork adapter"
)


_logger = logging.getLogger("oktimas.soduwork")


def is_soduwork_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SODUWORK_AVAILABLE


def soduwork_memory_add(text: str, namespace: str = "soduwork") -> str:
    """Store a note in the OKTIMAS memory layer under the SoduWork namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def soduwork_memory_search(query: str, namespace: str = "soduwork", k: int = 3) -> list:
    """Search OKTIMAS memory for SoduWork notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def soduwork_get_info() -> dict:
    """Return SoduWork integration info for discovery/registry."""
    return {
        "name": "SoduWork",
        "repo": "https://github.com/mdiri-ai/soduwork",
        "license": "unverified",
        "kind": "adapter",
        "available": _SODUWORK_AVAILABLE,
        "load_error": _SODUWORK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_soduwork_available",
            "soduwork_memory_add",
            "soduwork_memory_search",
        ],
    }


__all__ = [
    "is_soduwork_available",
    "soduwork_memory_add",
    "soduwork_memory_search",
    "soduwork_get_info",
]

if _SODUWORK_AVAILABLE:
    _logger.info("SoduWork adapter configured")
else:
    _logger.debug("SoduWork adapter not configured")
