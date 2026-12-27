"""ethers.js integration for OKTIMAS.

ethers.js (unverified) [622] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ethers-io/ethers.js

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ETHERS_JS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ETHERS_JS_ENDPOINT = _val
        break
_ETHERS_JS_AVAILABLE = bool(_ETHERS_JS_ENDPOINT)
_ETHERS_JS_IMPORT_ERROR = None if _ETHERS_JS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ethers.js adapter"
)


_logger = logging.getLogger("oktimas.ethers_js")


def is_ethers_js_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ETHERS_JS_AVAILABLE


def ethers_js_memory_add(text: str, namespace: str = "ethers_js") -> str:
    """Store a note in the OKTIMAS memory layer under the ethers.js namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ethers_js_memory_search(query: str, namespace: str = "ethers_js", k: int = 3) -> list:
    """Search OKTIMAS memory for ethers.js notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ethers_js_get_info() -> dict:
    """Return ethers.js integration info for discovery/registry."""
    return {
        "name": "ethers.js",
        "repo": "https://github.com/ethers-io/ethers.js",
        "license": "unverified",
        "kind": "adapter",
        "available": _ETHERS_JS_AVAILABLE,
        "load_error": _ETHERS_JS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ethers_js_available",
            "ethers_js_memory_add",
            "ethers_js_memory_search",
        ],
    }


__all__ = [
    "is_ethers_js_available",
    "ethers_js_memory_add",
    "ethers_js_memory_search",
    "ethers_js_get_info",
]

if _ETHERS_JS_AVAILABLE:
    _logger.info("ethers.js adapter configured")
else:
    _logger.debug("ethers.js adapter not configured")
