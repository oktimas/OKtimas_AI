"""jembi/openhim-core-js integration for OKTIMAS.

jembi/openhim-core-js (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jembi/openhim-core-js

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JEMBI_OPENHIM_CORE_JS_URL',)
_JEMBI_OPENHIM_CORE_JS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JEMBI_OPENHIM_CORE_JS_ENDPOINT = _val
        break
_JEMBI_OPENHIM_CORE_JS_AVAILABLE = bool(_JEMBI_OPENHIM_CORE_JS_ENDPOINT)
_JEMBI_OPENHIM_CORE_JS_IMPORT_ERROR = None if _JEMBI_OPENHIM_CORE_JS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the jembi/openhim-core-js adapter"
)


_logger = logging.getLogger("oktimas.jembi_openhim_core_js")


def is_jembi_openhim_core_js_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JEMBI_OPENHIM_CORE_JS_AVAILABLE


def jembi_openhim_core_js_memory_add(text: str, namespace: str = "jembi_openhim_core_js") -> str:
    """Store a note in the OKTIMAS memory layer under the jembi/openhim-core-js namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jembi_openhim_core_js_memory_search(query: str, namespace: str = "jembi_openhim_core_js", k: int = 3) -> list:
    """Search OKTIMAS memory for jembi/openhim-core-js notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jembi_openhim_core_js_get_info() -> dict:
    """Return jembi/openhim-core-js integration info for discovery/registry."""
    return {
        "name": "jembi/openhim-core-js",
        "repo": "https://github.com/jembi/openhim-core-js",
        "license": "unverified",
        "kind": "adapter",
        "available": _JEMBI_OPENHIM_CORE_JS_AVAILABLE,
        "load_error": _JEMBI_OPENHIM_CORE_JS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jembi_openhim_core_js_available",
            "jembi_openhim_core_js_memory_add",
            "jembi_openhim_core_js_memory_search",
        ],
    }


__all__ = [
    "is_jembi_openhim_core_js_available",
    "jembi_openhim_core_js_memory_add",
    "jembi_openhim_core_js_memory_search",
    "jembi_openhim_core_js_get_info",
]

if _JEMBI_OPENHIM_CORE_JS_AVAILABLE:
    _logger.info("jembi/openhim-core-js adapter configured")
else:
    _logger.debug("jembi/openhim-core-js adapter not configured")
