"""openpgpjs/openpgpjs integration for OKTIMAS.

openpgpjs/openpgpjs (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openpgpjs/openpgpjs

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENPGPJS_OPENPGPJS_URL',)
_OPENPGPJS_OPENPGPJS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENPGPJS_OPENPGPJS_ENDPOINT = _val
        break
_OPENPGPJS_OPENPGPJS_AVAILABLE = bool(_OPENPGPJS_OPENPGPJS_ENDPOINT)
_OPENPGPJS_OPENPGPJS_IMPORT_ERROR = None if _OPENPGPJS_OPENPGPJS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openpgpjs/openpgpjs adapter"
)


_logger = logging.getLogger("oktimas.openpgpjs_openpgpjs")


def is_openpgpjs_openpgpjs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENPGPJS_OPENPGPJS_AVAILABLE


def openpgpjs_openpgpjs_memory_add(text: str, namespace: str = "openpgpjs_openpgpjs") -> str:
    """Store a note in the OKTIMAS memory layer under the openpgpjs/openpgpjs namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openpgpjs_openpgpjs_memory_search(query: str, namespace: str = "openpgpjs_openpgpjs", k: int = 3) -> list:
    """Search OKTIMAS memory for openpgpjs/openpgpjs notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openpgpjs_openpgpjs_get_info() -> dict:
    """Return openpgpjs/openpgpjs integration info for discovery/registry."""
    return {
        "name": "openpgpjs/openpgpjs",
        "repo": "https://github.com/openpgpjs/openpgpjs",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENPGPJS_OPENPGPJS_AVAILABLE,
        "load_error": _OPENPGPJS_OPENPGPJS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openpgpjs_openpgpjs_available",
            "openpgpjs_openpgpjs_memory_add",
            "openpgpjs_openpgpjs_memory_search",
        ],
    }


__all__ = [
    "is_openpgpjs_openpgpjs_available",
    "openpgpjs_openpgpjs_memory_add",
    "openpgpjs_openpgpjs_memory_search",
    "openpgpjs_openpgpjs_get_info",
]

if _OPENPGPJS_OPENPGPJS_AVAILABLE:
    _logger.info("openpgpjs/openpgpjs adapter configured")
else:
    _logger.debug("openpgpjs/openpgpjs adapter not configured")
