"""Element Web integration for OKTIMAS.

Element Web (unverified) [693] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/element-hq/element-web

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ELEMENT_WEB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ELEMENT_WEB_ENDPOINT = _val
        break
_ELEMENT_WEB_AVAILABLE = bool(_ELEMENT_WEB_ENDPOINT)
_ELEMENT_WEB_IMPORT_ERROR = None if _ELEMENT_WEB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Element Web adapter"
)


_logger = logging.getLogger("oktimas.element_web")


def is_element_web_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ELEMENT_WEB_AVAILABLE


def element_web_memory_add(text: str, namespace: str = "element_web") -> str:
    """Store a note in the OKTIMAS memory layer under the Element Web namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def element_web_memory_search(query: str, namespace: str = "element_web", k: int = 3) -> list:
    """Search OKTIMAS memory for Element Web notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def element_web_get_info() -> dict:
    """Return Element Web integration info for discovery/registry."""
    return {
        "name": "Element Web",
        "repo": "https://github.com/element-hq/element-web",
        "license": "unverified",
        "kind": "adapter",
        "available": _ELEMENT_WEB_AVAILABLE,
        "load_error": _ELEMENT_WEB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_element_web_available",
            "element_web_memory_add",
            "element_web_memory_search",
        ],
    }


__all__ = [
    "is_element_web_available",
    "element_web_memory_add",
    "element_web_memory_search",
    "element_web_get_info",
]

if _ELEMENT_WEB_AVAILABLE:
    _logger.info("Element Web adapter configured")
else:
    _logger.debug("Element Web adapter not configured")
