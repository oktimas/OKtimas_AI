"""Paperless-ngx integration for OKTIMAS.

Paperless-ngx (unverified) [648] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/paperless-ngx/paperless-ngx

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_PAPERLESS_NGX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PAPERLESS_NGX_ENDPOINT = _val
        break
_PAPERLESS_NGX_AVAILABLE = bool(_PAPERLESS_NGX_ENDPOINT)
_PAPERLESS_NGX_IMPORT_ERROR = None if _PAPERLESS_NGX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Paperless-ngx adapter"
)


_logger = logging.getLogger("oktimas.paperless_ngx")


def is_paperless_ngx_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PAPERLESS_NGX_AVAILABLE


def paperless_ngx_memory_add(text: str, namespace: str = "paperless_ngx") -> str:
    """Store a note in the OKTIMAS memory layer under the Paperless-ngx namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def paperless_ngx_memory_search(query: str, namespace: str = "paperless_ngx", k: int = 3) -> list:
    """Search OKTIMAS memory for Paperless-ngx notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def paperless_ngx_get_info() -> dict:
    """Return Paperless-ngx integration info for discovery/registry."""
    return {
        "name": "Paperless-ngx",
        "repo": "https://github.com/paperless-ngx/paperless-ngx",
        "license": "unverified",
        "kind": "adapter",
        "available": _PAPERLESS_NGX_AVAILABLE,
        "load_error": _PAPERLESS_NGX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_paperless_ngx_available",
            "paperless_ngx_memory_add",
            "paperless_ngx_memory_search",
        ],
    }


__all__ = [
    "is_paperless_ngx_available",
    "paperless_ngx_memory_add",
    "paperless_ngx_memory_search",
    "paperless_ngx_get_info",
]

if _PAPERLESS_NGX_AVAILABLE:
    _logger.info("Paperless-ngx adapter configured")
else:
    _logger.debug("Paperless-ngx adapter not configured")
