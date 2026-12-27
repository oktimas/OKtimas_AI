"""serena integration for OKTIMAS.

serena (license NOASSERTION) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/oraios/serena

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ORAIOS_SERENA_URL',)
_ORAIOS_SERENA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ORAIOS_SERENA_ENDPOINT = _val
        break
_ORAIOS_SERENA_AVAILABLE = bool(_ORAIOS_SERENA_ENDPOINT)
_ORAIOS_SERENA_IMPORT_ERROR = None if _ORAIOS_SERENA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the serena adapter"
)


_logger = logging.getLogger("oktimas.oraios_serena")


def is_oraios_serena_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ORAIOS_SERENA_AVAILABLE


def oraios_serena_memory_add(text: str, namespace: str = "oraios_serena") -> str:
    """Store a note in the OKTIMAS memory layer under the serena namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def oraios_serena_memory_search(query: str, namespace: str = "oraios_serena", k: int = 3) -> list:
    """Search OKTIMAS memory for serena notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def oraios_serena_get_info() -> dict:
    """Return serena integration info for discovery/registry."""
    return {
        "name": "serena",
        "repo": "https://github.com/oraios/serena",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _ORAIOS_SERENA_AVAILABLE,
        "load_error": _ORAIOS_SERENA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_oraios_serena_available",
            "oraios_serena_memory_add",
            "oraios_serena_memory_search",
        ],
    }


__all__ = [
    "is_oraios_serena_available",
    "oraios_serena_memory_add",
    "oraios_serena_memory_search",
    "oraios_serena_get_info",
]

if _ORAIOS_SERENA_AVAILABLE:
    _logger.info("serena adapter configured")
else:
    _logger.debug("serena adapter not configured")
