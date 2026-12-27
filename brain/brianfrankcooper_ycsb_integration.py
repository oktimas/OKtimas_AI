"""brianfrankcooper/YCSB integration for OKTIMAS.

brianfrankcooper/YCSB (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/brianfrankcooper/YCSB

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BRIANFRANKCOOPER_YCSB_URL',)
_BRIANFRANKCOOPER_YCSB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BRIANFRANKCOOPER_YCSB_ENDPOINT = _val
        break
_BRIANFRANKCOOPER_YCSB_AVAILABLE = bool(_BRIANFRANKCOOPER_YCSB_ENDPOINT)
_BRIANFRANKCOOPER_YCSB_IMPORT_ERROR = None if _BRIANFRANKCOOPER_YCSB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the brianfrankcooper/YCSB adapter"
)


_logger = logging.getLogger("oktimas.brianfrankcooper_ycsb")


def is_brianfrankcooper_ycsb_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BRIANFRANKCOOPER_YCSB_AVAILABLE


def brianfrankcooper_ycsb_memory_add(text: str, namespace: str = "brianfrankcooper_ycsb") -> str:
    """Store a note in the OKTIMAS memory layer under the brianfrankcooper/YCSB namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def brianfrankcooper_ycsb_memory_search(query: str, namespace: str = "brianfrankcooper_ycsb", k: int = 3) -> list:
    """Search OKTIMAS memory for brianfrankcooper/YCSB notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def brianfrankcooper_ycsb_get_info() -> dict:
    """Return brianfrankcooper/YCSB integration info for discovery/registry."""
    return {
        "name": "brianfrankcooper/YCSB",
        "repo": "https://github.com/brianfrankcooper/YCSB",
        "license": "unverified",
        "kind": "adapter",
        "available": _BRIANFRANKCOOPER_YCSB_AVAILABLE,
        "load_error": _BRIANFRANKCOOPER_YCSB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_brianfrankcooper_ycsb_available",
            "brianfrankcooper_ycsb_memory_add",
            "brianfrankcooper_ycsb_memory_search",
        ],
    }


__all__ = [
    "is_brianfrankcooper_ycsb_available",
    "brianfrankcooper_ycsb_memory_add",
    "brianfrankcooper_ycsb_memory_search",
    "brianfrankcooper_ycsb_get_info",
]

if _BRIANFRANKCOOPER_YCSB_AVAILABLE:
    _logger.info("brianfrankcooper/YCSB adapter configured")
else:
    _logger.debug("brianfrankcooper/YCSB adapter not configured")
