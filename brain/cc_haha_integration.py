"""cc-haha integration for OKTIMAS.

cc-haha (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nanmicoder/cc-haha

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CC_HAHA_URL',)
_CC_HAHA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CC_HAHA_ENDPOINT = _val
        break
_CC_HAHA_AVAILABLE = bool(_CC_HAHA_ENDPOINT)
_CC_HAHA_IMPORT_ERROR = None if _CC_HAHA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cc-haha adapter"
)


_logger = logging.getLogger("oktimas.cc_haha")


def is_cc_haha_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CC_HAHA_AVAILABLE


def cc_haha_memory_add(text: str, namespace: str = "cc_haha") -> str:
    """Store a note in the OKTIMAS memory layer under the cc-haha namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cc_haha_memory_search(query: str, namespace: str = "cc_haha", k: int = 3) -> list:
    """Search OKTIMAS memory for cc-haha notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cc_haha_get_info() -> dict:
    """Return cc-haha integration info for discovery/registry."""
    return {
        "name": "cc-haha",
        "repo": "https://github.com/nanmicoder/cc-haha",
        "license": "unverified",
        "kind": "adapter",
        "available": _CC_HAHA_AVAILABLE,
        "load_error": _CC_HAHA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cc_haha_available",
            "cc_haha_memory_add",
            "cc_haha_memory_search",
        ],
    }


__all__ = [
    "is_cc_haha_available",
    "cc_haha_memory_add",
    "cc_haha_memory_search",
    "cc_haha_get_info",
]

if _CC_HAHA_AVAILABLE:
    _logger.info("cc-haha adapter configured")
else:
    _logger.debug("cc-haha adapter not configured")
