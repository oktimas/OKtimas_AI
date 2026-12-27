"""WebShop integration for OKTIMAS.

WebShop (Princeton License) [26] — optional Python package bridge with OKTIMAS memory.
https://github.com/princeton-nlp/WebShop

License: Princeton License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_WEBSHOP_AVAILABLE = False
_WEBSHOP_IMPORT_ERROR = None
try:
    import webshop  # type: ignore
    _WEBSHOP_AVAILABLE = True
    _WEBSHOP_IMPORT_ERROR = None
except BaseException as exc:
    _WEBSHOP_AVAILABLE = False
    _WEBSHOP_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.webshop")
_ENV_REQUIRED = ('WEBSHOP_URL',)


def is_webshop_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _WEBSHOP_AVAILABLE


def webshop_memory_add(text: str, namespace: str = "webshop") -> str:
    """Store a note in the OKTIMAS memory layer under the WebShop namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def webshop_memory_search(query: str, namespace: str = "webshop", k: int = 3) -> list:
    """Search OKTIMAS memory for WebShop notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def webshop_get_info() -> dict:
    """Return WebShop integration info for discovery/registry."""
    info = {
        "name": "WebShop",
        "repo": "https://github.com/princeton-nlp/WebShop",
        "license": "Princeton License",
        "package": "webshop",
        "available": _WEBSHOP_AVAILABLE,
        "load_error": _WEBSHOP_IMPORT_ERROR,
        "capabilities": [
            "is_webshop_available",
            "webshop_memory_add",
            "webshop_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_webshop_available",
    "webshop_memory_add",
    "webshop_memory_search",
    "webshop_get_info",
]

if _WEBSHOP_AVAILABLE:
    _logger.info("WebShop integration loaded")
else:
    _logger.debug("WebShop not available - no-op bridge")
