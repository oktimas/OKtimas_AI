"""scorm-again integration for OKTIMAS.

scorm-again (unverified) [1405] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jcputney/scorm-again

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SCORM_AGAIN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SCORM_AGAIN_ENDPOINT = _val
        break
_SCORM_AGAIN_AVAILABLE = bool(_SCORM_AGAIN_ENDPOINT)
_SCORM_AGAIN_IMPORT_ERROR = None if _SCORM_AGAIN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the scorm-again adapter"
)


_logger = logging.getLogger("oktimas.scorm_again")


def is_scorm_again_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SCORM_AGAIN_AVAILABLE


def scorm_again_memory_add(text: str, namespace: str = "scorm_again") -> str:
    """Store a note in the OKTIMAS memory layer under the scorm-again namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def scorm_again_memory_search(query: str, namespace: str = "scorm_again", k: int = 3) -> list:
    """Search OKTIMAS memory for scorm-again notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def scorm_again_get_info() -> dict:
    """Return scorm-again integration info for discovery/registry."""
    return {
        "name": "scorm-again",
        "repo": "https://github.com/jcputney/scorm-again",
        "license": "unverified",
        "kind": "adapter",
        "available": _SCORM_AGAIN_AVAILABLE,
        "load_error": _SCORM_AGAIN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_scorm_again_available",
            "scorm_again_memory_add",
            "scorm_again_memory_search",
        ],
    }


__all__ = [
    "is_scorm_again_available",
    "scorm_again_memory_add",
    "scorm_again_memory_search",
    "scorm_again_get_info",
]

if _SCORM_AGAIN_AVAILABLE:
    _logger.info("scorm-again adapter configured")
else:
    _logger.debug("scorm-again adapter not configured")
