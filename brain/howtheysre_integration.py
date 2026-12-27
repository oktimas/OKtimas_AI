"""howtheysre integration for OKTIMAS.

howtheysre (unverified) [1390] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/upgundecha/howtheysre

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_HOWTHEYSRE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HOWTHEYSRE_ENDPOINT = _val
        break
_HOWTHEYSRE_AVAILABLE = bool(_HOWTHEYSRE_ENDPOINT)
_HOWTHEYSRE_IMPORT_ERROR = None if _HOWTHEYSRE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the howtheysre adapter"
)


_logger = logging.getLogger("oktimas.howtheysre")


def is_howtheysre_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HOWTHEYSRE_AVAILABLE


def howtheysre_memory_add(text: str, namespace: str = "howtheysre") -> str:
    """Store a note in the OKTIMAS memory layer under the howtheysre namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def howtheysre_memory_search(query: str, namespace: str = "howtheysre", k: int = 3) -> list:
    """Search OKTIMAS memory for howtheysre notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def howtheysre_get_info() -> dict:
    """Return howtheysre integration info for discovery/registry."""
    return {
        "name": "howtheysre",
        "repo": "https://github.com/upgundecha/howtheysre",
        "license": "unverified",
        "kind": "adapter",
        "available": _HOWTHEYSRE_AVAILABLE,
        "load_error": _HOWTHEYSRE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_howtheysre_available",
            "howtheysre_memory_add",
            "howtheysre_memory_search",
        ],
    }


__all__ = [
    "is_howtheysre_available",
    "howtheysre_memory_add",
    "howtheysre_memory_search",
    "howtheysre_get_info",
]

if _HOWTHEYSRE_AVAILABLE:
    _logger.info("howtheysre adapter configured")
else:
    _logger.debug("howtheysre adapter not configured")
