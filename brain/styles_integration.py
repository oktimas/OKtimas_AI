"""csl-styles integration for OKTIMAS.

csl-styles (unverified) [1427] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/citation-style-language/styles

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_STYLES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STYLES_ENDPOINT = _val
        break
_STYLES_AVAILABLE = bool(_STYLES_ENDPOINT)
_STYLES_IMPORT_ERROR = None if _STYLES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the csl-styles adapter"
)


_logger = logging.getLogger("oktimas.styles")


def is_styles_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STYLES_AVAILABLE


def styles_memory_add(text: str, namespace: str = "styles") -> str:
    """Store a note in the OKTIMAS memory layer under the csl-styles namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def styles_memory_search(query: str, namespace: str = "styles", k: int = 3) -> list:
    """Search OKTIMAS memory for csl-styles notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def styles_get_info() -> dict:
    """Return csl-styles integration info for discovery/registry."""
    return {
        "name": "csl-styles",
        "repo": "https://github.com/citation-style-language/styles",
        "license": "unverified",
        "kind": "adapter",
        "available": _STYLES_AVAILABLE,
        "load_error": _STYLES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_styles_available",
            "styles_memory_add",
            "styles_memory_search",
        ],
    }


__all__ = [
    "is_styles_available",
    "styles_memory_add",
    "styles_memory_search",
    "styles_get_info",
]

if _STYLES_AVAILABLE:
    _logger.info("csl-styles adapter configured")
else:
    _logger.debug("csl-styles adapter not configured")
