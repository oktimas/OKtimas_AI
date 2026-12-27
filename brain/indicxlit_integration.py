"""AI4Bharat/IndicXlit integration for OKTIMAS.

AI4Bharat/IndicXlit (unverified) [1106] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/AI4Bharat/IndicXlit

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_INDICXLIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INDICXLIT_ENDPOINT = _val
        break
_INDICXLIT_AVAILABLE = bool(_INDICXLIT_ENDPOINT)
_INDICXLIT_IMPORT_ERROR = None if _INDICXLIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AI4Bharat/IndicXlit adapter"
)


_logger = logging.getLogger("oktimas.indicxlit")


def is_indicxlit_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INDICXLIT_AVAILABLE


def indicxlit_memory_add(text: str, namespace: str = "indicxlit") -> str:
    """Store a note in the OKTIMAS memory layer under the AI4Bharat/IndicXlit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def indicxlit_memory_search(query: str, namespace: str = "indicxlit", k: int = 3) -> list:
    """Search OKTIMAS memory for AI4Bharat/IndicXlit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def indicxlit_get_info() -> dict:
    """Return AI4Bharat/IndicXlit integration info for discovery/registry."""
    return {
        "name": "AI4Bharat/IndicXlit",
        "repo": "https://github.com/AI4Bharat/IndicXlit",
        "license": "unverified",
        "kind": "adapter",
        "available": _INDICXLIT_AVAILABLE,
        "load_error": _INDICXLIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_indicxlit_available",
            "indicxlit_memory_add",
            "indicxlit_memory_search",
        ],
    }


__all__ = [
    "is_indicxlit_available",
    "indicxlit_memory_add",
    "indicxlit_memory_search",
    "indicxlit_get_info",
]

if _INDICXLIT_AVAILABLE:
    _logger.info("AI4Bharat/IndicXlit adapter configured")
else:
    _logger.debug("AI4Bharat/IndicXlit adapter not configured")
