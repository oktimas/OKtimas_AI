"""UForm integration for OKTIMAS.

UForm (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/unum-cloud/uform

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UFORM_URL',)
_UFORM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UFORM_ENDPOINT = _val
        break
_UFORM_AVAILABLE = bool(_UFORM_ENDPOINT)
_UFORM_IMPORT_ERROR = None if _UFORM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the UForm adapter"
)


_logger = logging.getLogger("oktimas.uform")


def is_uform_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UFORM_AVAILABLE


def uform_memory_add(text: str, namespace: str = "uform") -> str:
    """Store a note in the OKTIMAS memory layer under the UForm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def uform_memory_search(query: str, namespace: str = "uform", k: int = 3) -> list:
    """Search OKTIMAS memory for UForm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def uform_get_info() -> dict:
    """Return UForm integration info for discovery/registry."""
    return {
        "name": "UForm",
        "repo": "https://github.com/unum-cloud/uform",
        "license": "unverified",
        "kind": "adapter",
        "available": _UFORM_AVAILABLE,
        "load_error": _UFORM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_uform_available",
            "uform_memory_add",
            "uform_memory_search",
        ],
    }


__all__ = [
    "is_uform_available",
    "uform_memory_add",
    "uform_memory_search",
    "uform_get_info",
]

if _UFORM_AVAILABLE:
    _logger.info("UForm adapter configured")
else:
    _logger.debug("UForm adapter not configured")
