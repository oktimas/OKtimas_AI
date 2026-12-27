"""text-to-cad integration for OKTIMAS.

text-to-cad (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/earthtojake/text-to-cad

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TEXT_TO_CAD_URL',)
_TEXT_TO_CAD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TEXT_TO_CAD_ENDPOINT = _val
        break
_TEXT_TO_CAD_AVAILABLE = bool(_TEXT_TO_CAD_ENDPOINT)
_TEXT_TO_CAD_IMPORT_ERROR = None if _TEXT_TO_CAD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the text-to-cad adapter"
)


_logger = logging.getLogger("oktimas.text_to_cad")


def is_text_to_cad_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TEXT_TO_CAD_AVAILABLE


def text_to_cad_memory_add(text: str, namespace: str = "text_to_cad") -> str:
    """Store a note in the OKTIMAS memory layer under the text-to-cad namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def text_to_cad_memory_search(query: str, namespace: str = "text_to_cad", k: int = 3) -> list:
    """Search OKTIMAS memory for text-to-cad notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def text_to_cad_get_info() -> dict:
    """Return text-to-cad integration info for discovery/registry."""
    return {
        "name": "text-to-cad",
        "repo": "https://github.com/earthtojake/text-to-cad",
        "license": "unverified",
        "kind": "adapter",
        "available": _TEXT_TO_CAD_AVAILABLE,
        "load_error": _TEXT_TO_CAD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_text_to_cad_available",
            "text_to_cad_memory_add",
            "text_to_cad_memory_search",
        ],
    }


__all__ = [
    "is_text_to_cad_available",
    "text_to_cad_memory_add",
    "text_to_cad_memory_search",
    "text_to_cad_get_info",
]

if _TEXT_TO_CAD_AVAILABLE:
    _logger.info("text-to-cad adapter configured")
else:
    _logger.debug("text-to-cad adapter not configured")
