"""OpenClawChineseTranslation integration for OKTIMAS.

OpenClawChineseTranslation (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/1186258278/OpenClawChineseTranslation

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENCLAWCHINESETRANSLATION_URL',)
_OPENCLAWCHINESETRANSLATION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENCLAWCHINESETRANSLATION_ENDPOINT = _val
        break
_OPENCLAWCHINESETRANSLATION_AVAILABLE = bool(_OPENCLAWCHINESETRANSLATION_ENDPOINT)
_OPENCLAWCHINESETRANSLATION_IMPORT_ERROR = None if _OPENCLAWCHINESETRANSLATION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenClawChineseTranslation adapter"
)


_logger = logging.getLogger("oktimas.openclawchinesetranslation")


def is_openclawchinesetranslation_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENCLAWCHINESETRANSLATION_AVAILABLE


def openclawchinesetranslation_memory_add(text: str, namespace: str = "openclawchinesetranslation") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenClawChineseTranslation namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openclawchinesetranslation_memory_search(query: str, namespace: str = "openclawchinesetranslation", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenClawChineseTranslation notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openclawchinesetranslation_get_info() -> dict:
    """Return OpenClawChineseTranslation integration info for discovery/registry."""
    return {
        "name": "OpenClawChineseTranslation",
        "repo": "https://github.com/1186258278/OpenClawChineseTranslation",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENCLAWCHINESETRANSLATION_AVAILABLE,
        "load_error": _OPENCLAWCHINESETRANSLATION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openclawchinesetranslation_available",
            "openclawchinesetranslation_memory_add",
            "openclawchinesetranslation_memory_search",
        ],
    }


__all__ = [
    "is_openclawchinesetranslation_available",
    "openclawchinesetranslation_memory_add",
    "openclawchinesetranslation_memory_search",
    "openclawchinesetranslation_get_info",
]

if _OPENCLAWCHINESETRANSLATION_AVAILABLE:
    _logger.info("OpenClawChineseTranslation adapter configured")
else:
    _logger.debug("OpenClawChineseTranslation adapter not configured")
