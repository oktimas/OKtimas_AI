"""NannyML integration for OKTIMAS.

NannyML (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nannyml/nannyml

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NANNYML_URL',)
_NANNYML_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NANNYML_ENDPOINT = _val
        break
_NANNYML_AVAILABLE = bool(_NANNYML_ENDPOINT)
_NANNYML_IMPORT_ERROR = None if _NANNYML_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NannyML adapter"
)


_logger = logging.getLogger("oktimas.nannyml")


def is_nannyml_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NANNYML_AVAILABLE


def nannyml_memory_add(text: str, namespace: str = "nannyml") -> str:
    """Store a note in the OKTIMAS memory layer under the NannyML namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nannyml_memory_search(query: str, namespace: str = "nannyml", k: int = 3) -> list:
    """Search OKTIMAS memory for NannyML notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nannyml_get_info() -> dict:
    """Return NannyML integration info for discovery/registry."""
    return {
        "name": "NannyML",
        "repo": "https://github.com/nannyml/nannyml",
        "license": "unverified",
        "kind": "adapter",
        "available": _NANNYML_AVAILABLE,
        "load_error": _NANNYML_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nannyml_available",
            "nannyml_memory_add",
            "nannyml_memory_search",
        ],
    }


__all__ = [
    "is_nannyml_available",
    "nannyml_memory_add",
    "nannyml_memory_search",
    "nannyml_get_info",
]

if _NANNYML_AVAILABLE:
    _logger.info("NannyML adapter configured")
else:
    _logger.debug("NannyML adapter not configured")
