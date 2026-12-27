"""thegreenwebfoundation/co2.js integration for OKTIMAS.

thegreenwebfoundation/co2.js (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/thegreenwebfoundation/co2.js

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('THEGREENWEBFOUNDATION_CO2_JS_URL',)
_THEGREENWEBFOUNDATION_CO2_JS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _THEGREENWEBFOUNDATION_CO2_JS_ENDPOINT = _val
        break
_THEGREENWEBFOUNDATION_CO2_JS_AVAILABLE = bool(_THEGREENWEBFOUNDATION_CO2_JS_ENDPOINT)
_THEGREENWEBFOUNDATION_CO2_JS_IMPORT_ERROR = None if _THEGREENWEBFOUNDATION_CO2_JS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the thegreenwebfoundation/co2.js adapter"
)


_logger = logging.getLogger("oktimas.thegreenwebfoundation_co2_js")


def is_thegreenwebfoundation_co2_js_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _THEGREENWEBFOUNDATION_CO2_JS_AVAILABLE


def thegreenwebfoundation_co2_js_memory_add(text: str, namespace: str = "thegreenwebfoundation_co2_js") -> str:
    """Store a note in the OKTIMAS memory layer under the thegreenwebfoundation/co2.js namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def thegreenwebfoundation_co2_js_memory_search(query: str, namespace: str = "thegreenwebfoundation_co2_js", k: int = 3) -> list:
    """Search OKTIMAS memory for thegreenwebfoundation/co2.js notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def thegreenwebfoundation_co2_js_get_info() -> dict:
    """Return thegreenwebfoundation/co2.js integration info for discovery/registry."""
    return {
        "name": "thegreenwebfoundation/co2.js",
        "repo": "https://github.com/thegreenwebfoundation/co2.js",
        "license": "unverified",
        "kind": "adapter",
        "available": _THEGREENWEBFOUNDATION_CO2_JS_AVAILABLE,
        "load_error": _THEGREENWEBFOUNDATION_CO2_JS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_thegreenwebfoundation_co2_js_available",
            "thegreenwebfoundation_co2_js_memory_add",
            "thegreenwebfoundation_co2_js_memory_search",
        ],
    }


__all__ = [
    "is_thegreenwebfoundation_co2_js_available",
    "thegreenwebfoundation_co2_js_memory_add",
    "thegreenwebfoundation_co2_js_memory_search",
    "thegreenwebfoundation_co2_js_get_info",
]

if _THEGREENWEBFOUNDATION_CO2_JS_AVAILABLE:
    _logger.info("thegreenwebfoundation/co2.js adapter configured")
else:
    _logger.debug("thegreenwebfoundation/co2.js adapter not configured")
