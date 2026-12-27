"""EasyJailbreak integration for OKTIMAS.

EasyJailbreak (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/easyjailbreak/easyjailbreak

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EASYJAILBREAK_URL',)
_EASYJAILBREAK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EASYJAILBREAK_ENDPOINT = _val
        break
_EASYJAILBREAK_AVAILABLE = bool(_EASYJAILBREAK_ENDPOINT)
_EASYJAILBREAK_IMPORT_ERROR = None if _EASYJAILBREAK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the EasyJailbreak adapter"
)


_logger = logging.getLogger("oktimas.easyjailbreak")


def is_easyjailbreak_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EASYJAILBREAK_AVAILABLE


def easyjailbreak_memory_add(text: str, namespace: str = "easyjailbreak") -> str:
    """Store a note in the OKTIMAS memory layer under the EasyJailbreak namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def easyjailbreak_memory_search(query: str, namespace: str = "easyjailbreak", k: int = 3) -> list:
    """Search OKTIMAS memory for EasyJailbreak notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def easyjailbreak_get_info() -> dict:
    """Return EasyJailbreak integration info for discovery/registry."""
    return {
        "name": "EasyJailbreak",
        "repo": "https://github.com/easyjailbreak/easyjailbreak",
        "license": "unverified",
        "kind": "adapter",
        "available": _EASYJAILBREAK_AVAILABLE,
        "load_error": _EASYJAILBREAK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_easyjailbreak_available",
            "easyjailbreak_memory_add",
            "easyjailbreak_memory_search",
        ],
    }


__all__ = [
    "is_easyjailbreak_available",
    "easyjailbreak_memory_add",
    "easyjailbreak_memory_search",
    "easyjailbreak_get_info",
]

if _EASYJAILBREAK_AVAILABLE:
    _logger.info("EasyJailbreak adapter configured")
else:
    _logger.debug("EasyJailbreak adapter not configured")
