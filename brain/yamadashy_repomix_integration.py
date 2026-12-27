"""repomix integration for OKTIMAS.

repomix (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/yamadashy/repomix

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('YAMADASHY_REPOMIX_URL',)
_YAMADASHY_REPOMIX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _YAMADASHY_REPOMIX_ENDPOINT = _val
        break
_YAMADASHY_REPOMIX_AVAILABLE = bool(_YAMADASHY_REPOMIX_ENDPOINT)
_YAMADASHY_REPOMIX_IMPORT_ERROR = None if _YAMADASHY_REPOMIX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the repomix adapter"
)


_logger = logging.getLogger("oktimas.yamadashy_repomix")


def is_yamadashy_repomix_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _YAMADASHY_REPOMIX_AVAILABLE


def yamadashy_repomix_memory_add(text: str, namespace: str = "yamadashy_repomix") -> str:
    """Store a note in the OKTIMAS memory layer under the repomix namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def yamadashy_repomix_memory_search(query: str, namespace: str = "yamadashy_repomix", k: int = 3) -> list:
    """Search OKTIMAS memory for repomix notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def yamadashy_repomix_get_info() -> dict:
    """Return repomix integration info for discovery/registry."""
    return {
        "name": "repomix",
        "repo": "https://github.com/yamadashy/repomix",
        "license": "MIT",
        "kind": "adapter",
        "available": _YAMADASHY_REPOMIX_AVAILABLE,
        "load_error": _YAMADASHY_REPOMIX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_yamadashy_repomix_available",
            "yamadashy_repomix_memory_add",
            "yamadashy_repomix_memory_search",
        ],
    }


__all__ = [
    "is_yamadashy_repomix_available",
    "yamadashy_repomix_memory_add",
    "yamadashy_repomix_memory_search",
    "yamadashy_repomix_get_info",
]

if _YAMADASHY_REPOMIX_AVAILABLE:
    _logger.info("repomix adapter configured")
else:
    _logger.debug("repomix adapter not configured")
