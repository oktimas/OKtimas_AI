"""chaosmonkey integration for OKTIMAS.

chaosmonkey (unverified) [1392] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Netflix/chaosmonkey

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CHAOSMONKEY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHAOSMONKEY_ENDPOINT = _val
        break
_CHAOSMONKEY_AVAILABLE = bool(_CHAOSMONKEY_ENDPOINT)
_CHAOSMONKEY_IMPORT_ERROR = None if _CHAOSMONKEY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the chaosmonkey adapter"
)


_logger = logging.getLogger("oktimas.chaosmonkey")


def is_chaosmonkey_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHAOSMONKEY_AVAILABLE


def chaosmonkey_memory_add(text: str, namespace: str = "chaosmonkey") -> str:
    """Store a note in the OKTIMAS memory layer under the chaosmonkey namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chaosmonkey_memory_search(query: str, namespace: str = "chaosmonkey", k: int = 3) -> list:
    """Search OKTIMAS memory for chaosmonkey notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chaosmonkey_get_info() -> dict:
    """Return chaosmonkey integration info for discovery/registry."""
    return {
        "name": "chaosmonkey",
        "repo": "https://github.com/Netflix/chaosmonkey",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHAOSMONKEY_AVAILABLE,
        "load_error": _CHAOSMONKEY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chaosmonkey_available",
            "chaosmonkey_memory_add",
            "chaosmonkey_memory_search",
        ],
    }


__all__ = [
    "is_chaosmonkey_available",
    "chaosmonkey_memory_add",
    "chaosmonkey_memory_search",
    "chaosmonkey_get_info",
]

if _CHAOSMONKEY_AVAILABLE:
    _logger.info("chaosmonkey adapter configured")
else:
    _logger.debug("chaosmonkey adapter not configured")
