"""saalis integration for OKTIMAS.

saalis (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ulhaqi12/saalis

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SAALIS_URL',)
_SAALIS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SAALIS_ENDPOINT = _val
        break
_SAALIS_AVAILABLE = bool(_SAALIS_ENDPOINT)
_SAALIS_IMPORT_ERROR = None if _SAALIS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the saalis adapter"
)


_logger = logging.getLogger("oktimas.saalis")


def is_saalis_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SAALIS_AVAILABLE


def saalis_memory_add(text: str, namespace: str = "saalis") -> str:
    """Store a note in the OKTIMAS memory layer under the saalis namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def saalis_memory_search(query: str, namespace: str = "saalis", k: int = 3) -> list:
    """Search OKTIMAS memory for saalis notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def saalis_get_info() -> dict:
    """Return saalis integration info for discovery/registry."""
    return {
        "name": "saalis",
        "repo": "https://github.com/ulhaqi12/saalis",
        "license": "unverified",
        "kind": "adapter",
        "available": _SAALIS_AVAILABLE,
        "load_error": _SAALIS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_saalis_available",
            "saalis_memory_add",
            "saalis_memory_search",
        ],
    }


__all__ = [
    "is_saalis_available",
    "saalis_memory_add",
    "saalis_memory_search",
    "saalis_get_info",
]

if _SAALIS_AVAILABLE:
    _logger.info("saalis adapter configured")
else:
    _logger.debug("saalis adapter not configured")
