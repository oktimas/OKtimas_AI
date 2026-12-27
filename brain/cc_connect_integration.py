"""cc-connect integration for OKTIMAS.

cc-connect (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/chenhg5/cc-connect

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CC_CONNECT_URL',)
_CC_CONNECT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CC_CONNECT_ENDPOINT = _val
        break
_CC_CONNECT_AVAILABLE = bool(_CC_CONNECT_ENDPOINT)
_CC_CONNECT_IMPORT_ERROR = None if _CC_CONNECT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cc-connect adapter"
)


_logger = logging.getLogger("oktimas.cc_connect")


def is_cc_connect_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CC_CONNECT_AVAILABLE


def cc_connect_memory_add(text: str, namespace: str = "cc_connect") -> str:
    """Store a note in the OKTIMAS memory layer under the cc-connect namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cc_connect_memory_search(query: str, namespace: str = "cc_connect", k: int = 3) -> list:
    """Search OKTIMAS memory for cc-connect notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cc_connect_get_info() -> dict:
    """Return cc-connect integration info for discovery/registry."""
    return {
        "name": "cc-connect",
        "repo": "https://github.com/chenhg5/cc-connect",
        "license": "unverified",
        "kind": "adapter",
        "available": _CC_CONNECT_AVAILABLE,
        "load_error": _CC_CONNECT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cc_connect_available",
            "cc_connect_memory_add",
            "cc_connect_memory_search",
        ],
    }


__all__ = [
    "is_cc_connect_available",
    "cc_connect_memory_add",
    "cc_connect_memory_search",
    "cc_connect_get_info",
]

if _CC_CONNECT_AVAILABLE:
    _logger.info("cc-connect adapter configured")
else:
    _logger.debug("cc-connect adapter not configured")
