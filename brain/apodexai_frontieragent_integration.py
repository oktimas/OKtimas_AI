"""FrontierAgent integration for OKTIMAS.

FrontierAgent (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/apodexai/frontieragent

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('APODEXAI_FRONTIERAGENT_URL',)
_APODEXAI_FRONTIERAGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _APODEXAI_FRONTIERAGENT_ENDPOINT = _val
        break
_APODEXAI_FRONTIERAGENT_AVAILABLE = bool(_APODEXAI_FRONTIERAGENT_ENDPOINT)
_APODEXAI_FRONTIERAGENT_IMPORT_ERROR = None if _APODEXAI_FRONTIERAGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the FrontierAgent adapter"
)


_logger = logging.getLogger("oktimas.apodexai_frontieragent")


def is_apodexai_frontieragent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _APODEXAI_FRONTIERAGENT_AVAILABLE


def apodexai_frontieragent_memory_add(text: str, namespace: str = "apodexai_frontieragent") -> str:
    """Store a note in the OKTIMAS memory layer under the FrontierAgent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def apodexai_frontieragent_memory_search(query: str, namespace: str = "apodexai_frontieragent", k: int = 3) -> list:
    """Search OKTIMAS memory for FrontierAgent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def apodexai_frontieragent_get_info() -> dict:
    """Return FrontierAgent integration info for discovery/registry."""
    return {
        "name": "FrontierAgent",
        "repo": "https://github.com/apodexai/frontieragent",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _APODEXAI_FRONTIERAGENT_AVAILABLE,
        "load_error": _APODEXAI_FRONTIERAGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_apodexai_frontieragent_available",
            "apodexai_frontieragent_memory_add",
            "apodexai_frontieragent_memory_search",
        ],
    }


__all__ = [
    "is_apodexai_frontieragent_available",
    "apodexai_frontieragent_memory_add",
    "apodexai_frontieragent_memory_search",
    "apodexai_frontieragent_get_info",
]

if _APODEXAI_FRONTIERAGENT_AVAILABLE:
    _logger.info("FrontierAgent adapter configured")
else:
    _logger.debug("FrontierAgent adapter not configured")
