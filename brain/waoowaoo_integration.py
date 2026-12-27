"""waoowaoo integration for OKTIMAS.

waoowaoo (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/waooai/waoowaoo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WAOOWAOO_URL',)
_WAOOWAOO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WAOOWAOO_ENDPOINT = _val
        break
_WAOOWAOO_AVAILABLE = bool(_WAOOWAOO_ENDPOINT)
_WAOOWAOO_IMPORT_ERROR = None if _WAOOWAOO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the waoowaoo adapter"
)


_logger = logging.getLogger("oktimas.waoowaoo")


def is_waoowaoo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WAOOWAOO_AVAILABLE


def waoowaoo_memory_add(text: str, namespace: str = "waoowaoo") -> str:
    """Store a note in the OKTIMAS memory layer under the waoowaoo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def waoowaoo_memory_search(query: str, namespace: str = "waoowaoo", k: int = 3) -> list:
    """Search OKTIMAS memory for waoowaoo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def waoowaoo_get_info() -> dict:
    """Return waoowaoo integration info for discovery/registry."""
    return {
        "name": "waoowaoo",
        "repo": "https://github.com/waooai/waoowaoo",
        "license": "unverified",
        "kind": "adapter",
        "available": _WAOOWAOO_AVAILABLE,
        "load_error": _WAOOWAOO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_waoowaoo_available",
            "waoowaoo_memory_add",
            "waoowaoo_memory_search",
        ],
    }


__all__ = [
    "is_waoowaoo_available",
    "waoowaoo_memory_add",
    "waoowaoo_memory_search",
    "waoowaoo_get_info",
]

if _WAOOWAOO_AVAILABLE:
    _logger.info("waoowaoo adapter configured")
else:
    _logger.debug("waoowaoo adapter not configured")
