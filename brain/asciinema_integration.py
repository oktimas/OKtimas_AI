"""asciinema integration for OKTIMAS.

asciinema (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/asciinema/asciinema

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ASCIINEMA_URL',)
_ASCIINEMA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ASCIINEMA_ENDPOINT = _val
        break
_ASCIINEMA_AVAILABLE = bool(_ASCIINEMA_ENDPOINT)
_ASCIINEMA_IMPORT_ERROR = None if _ASCIINEMA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the asciinema adapter"
)


_logger = logging.getLogger("oktimas.asciinema")


def is_asciinema_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ASCIINEMA_AVAILABLE


def asciinema_memory_add(text: str, namespace: str = "asciinema") -> str:
    """Store a note in the OKTIMAS memory layer under the asciinema namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def asciinema_memory_search(query: str, namespace: str = "asciinema", k: int = 3) -> list:
    """Search OKTIMAS memory for asciinema notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def asciinema_get_info() -> dict:
    """Return asciinema integration info for discovery/registry."""
    return {
        "name": "asciinema",
        "repo": "https://github.com/asciinema/asciinema",
        "license": "unverified",
        "kind": "adapter",
        "available": _ASCIINEMA_AVAILABLE,
        "load_error": _ASCIINEMA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_asciinema_available",
            "asciinema_memory_add",
            "asciinema_memory_search",
        ],
    }


__all__ = [
    "is_asciinema_available",
    "asciinema_memory_add",
    "asciinema_memory_search",
    "asciinema_get_info",
]

if _ASCIINEMA_AVAILABLE:
    _logger.info("asciinema adapter configured")
else:
    _logger.debug("asciinema adapter not configured")
