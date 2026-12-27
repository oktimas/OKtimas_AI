"""intentkit integration for OKTIMAS.

intentkit (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/crestalnetwork/intentkit

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CRESTALNETWORK_INTENTKIT_URL',)
_CRESTALNETWORK_INTENTKIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CRESTALNETWORK_INTENTKIT_ENDPOINT = _val
        break
_CRESTALNETWORK_INTENTKIT_AVAILABLE = bool(_CRESTALNETWORK_INTENTKIT_ENDPOINT)
_CRESTALNETWORK_INTENTKIT_IMPORT_ERROR = None if _CRESTALNETWORK_INTENTKIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the intentkit adapter"
)


_logger = logging.getLogger("oktimas.crestalnetwork_intentkit")


def is_crestalnetwork_intentkit_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CRESTALNETWORK_INTENTKIT_AVAILABLE


def crestalnetwork_intentkit_memory_add(text: str, namespace: str = "crestalnetwork_intentkit") -> str:
    """Store a note in the OKTIMAS memory layer under the intentkit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def crestalnetwork_intentkit_memory_search(query: str, namespace: str = "crestalnetwork_intentkit", k: int = 3) -> list:
    """Search OKTIMAS memory for intentkit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def crestalnetwork_intentkit_get_info() -> dict:
    """Return intentkit integration info for discovery/registry."""
    return {
        "name": "intentkit",
        "repo": "https://github.com/crestalnetwork/intentkit",
        "license": "MIT",
        "kind": "adapter",
        "available": _CRESTALNETWORK_INTENTKIT_AVAILABLE,
        "load_error": _CRESTALNETWORK_INTENTKIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_crestalnetwork_intentkit_available",
            "crestalnetwork_intentkit_memory_add",
            "crestalnetwork_intentkit_memory_search",
        ],
    }


__all__ = [
    "is_crestalnetwork_intentkit_available",
    "crestalnetwork_intentkit_memory_add",
    "crestalnetwork_intentkit_memory_search",
    "crestalnetwork_intentkit_get_info",
]

if _CRESTALNETWORK_INTENTKIT_AVAILABLE:
    _logger.info("intentkit adapter configured")
else:
    _logger.debug("intentkit adapter not configured")
