"""openGym integration for OKTIMAS.

openGym (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/duartesantos8/opengym

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENGYM_URL',)
_OPENGYM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENGYM_ENDPOINT = _val
        break
_OPENGYM_AVAILABLE = bool(_OPENGYM_ENDPOINT)
_OPENGYM_IMPORT_ERROR = None if _OPENGYM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openGym adapter"
)


_logger = logging.getLogger("oktimas.opengym")


def is_opengym_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENGYM_AVAILABLE


def opengym_memory_add(text: str, namespace: str = "opengym") -> str:
    """Store a note in the OKTIMAS memory layer under the openGym namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opengym_memory_search(query: str, namespace: str = "opengym", k: int = 3) -> list:
    """Search OKTIMAS memory for openGym notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opengym_get_info() -> dict:
    """Return openGym integration info for discovery/registry."""
    return {
        "name": "openGym",
        "repo": "https://github.com/duartesantos8/opengym",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENGYM_AVAILABLE,
        "load_error": _OPENGYM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opengym_available",
            "opengym_memory_add",
            "opengym_memory_search",
        ],
    }


__all__ = [
    "is_opengym_available",
    "opengym_memory_add",
    "opengym_memory_search",
    "opengym_get_info",
]

if _OPENGYM_AVAILABLE:
    _logger.info("openGym adapter configured")
else:
    _logger.debug("openGym adapter not configured")
