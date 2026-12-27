"""espeak-ng integration for OKTIMAS.

espeak-ng (unverified) [1360] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/espeak-ng/espeak-ng

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ESPEAK_NG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ESPEAK_NG_ENDPOINT = _val
        break
_ESPEAK_NG_AVAILABLE = bool(_ESPEAK_NG_ENDPOINT)
_ESPEAK_NG_IMPORT_ERROR = None if _ESPEAK_NG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the espeak-ng adapter"
)


_logger = logging.getLogger("oktimas.espeak_ng")


def is_espeak_ng_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ESPEAK_NG_AVAILABLE


def espeak_ng_memory_add(text: str, namespace: str = "espeak_ng") -> str:
    """Store a note in the OKTIMAS memory layer under the espeak-ng namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def espeak_ng_memory_search(query: str, namespace: str = "espeak_ng", k: int = 3) -> list:
    """Search OKTIMAS memory for espeak-ng notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def espeak_ng_get_info() -> dict:
    """Return espeak-ng integration info for discovery/registry."""
    return {
        "name": "espeak-ng",
        "repo": "https://github.com/espeak-ng/espeak-ng",
        "license": "unverified",
        "kind": "adapter",
        "available": _ESPEAK_NG_AVAILABLE,
        "load_error": _ESPEAK_NG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_espeak_ng_available",
            "espeak_ng_memory_add",
            "espeak_ng_memory_search",
        ],
    }


__all__ = [
    "is_espeak_ng_available",
    "espeak_ng_memory_add",
    "espeak_ng_memory_search",
    "espeak_ng_get_info",
]

if _ESPEAK_NG_AVAILABLE:
    _logger.info("espeak-ng adapter configured")
else:
    _logger.debug("espeak-ng adapter not configured")
