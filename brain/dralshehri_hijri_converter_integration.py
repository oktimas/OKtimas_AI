"""dralshehri/hijri-converter integration for OKTIMAS.

dralshehri/hijri-converter (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dralshehri/hijri-converter

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DRALSHEHRI_HIJRI_CONVERTER_URL',)
_DRALSHEHRI_HIJRI_CONVERTER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DRALSHEHRI_HIJRI_CONVERTER_ENDPOINT = _val
        break
_DRALSHEHRI_HIJRI_CONVERTER_AVAILABLE = bool(_DRALSHEHRI_HIJRI_CONVERTER_ENDPOINT)
_DRALSHEHRI_HIJRI_CONVERTER_IMPORT_ERROR = None if _DRALSHEHRI_HIJRI_CONVERTER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dralshehri/hijri-converter adapter"
)


_logger = logging.getLogger("oktimas.dralshehri_hijri_converter")


def is_dralshehri_hijri_converter_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DRALSHEHRI_HIJRI_CONVERTER_AVAILABLE


def dralshehri_hijri_converter_memory_add(text: str, namespace: str = "dralshehri_hijri_converter") -> str:
    """Store a note in the OKTIMAS memory layer under the dralshehri/hijri-converter namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dralshehri_hijri_converter_memory_search(query: str, namespace: str = "dralshehri_hijri_converter", k: int = 3) -> list:
    """Search OKTIMAS memory for dralshehri/hijri-converter notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dralshehri_hijri_converter_get_info() -> dict:
    """Return dralshehri/hijri-converter integration info for discovery/registry."""
    return {
        "name": "dralshehri/hijri-converter",
        "repo": "https://github.com/dralshehri/hijri-converter",
        "license": "unverified",
        "kind": "adapter",
        "available": _DRALSHEHRI_HIJRI_CONVERTER_AVAILABLE,
        "load_error": _DRALSHEHRI_HIJRI_CONVERTER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dralshehri_hijri_converter_available",
            "dralshehri_hijri_converter_memory_add",
            "dralshehri_hijri_converter_memory_search",
        ],
    }


__all__ = [
    "is_dralshehri_hijri_converter_available",
    "dralshehri_hijri_converter_memory_add",
    "dralshehri_hijri_converter_memory_search",
    "dralshehri_hijri_converter_get_info",
]

if _DRALSHEHRI_HIJRI_CONVERTER_AVAILABLE:
    _logger.info("dralshehri/hijri-converter adapter configured")
else:
    _logger.debug("dralshehri/hijri-converter adapter not configured")
