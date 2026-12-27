"""bassmaster187/TeslaLogger integration for OKTIMAS.

bassmaster187/TeslaLogger (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bassmaster187/TeslaLogger

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BASSMASTER187_TESLALOGGER_URL',)
_BASSMASTER187_TESLALOGGER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BASSMASTER187_TESLALOGGER_ENDPOINT = _val
        break
_BASSMASTER187_TESLALOGGER_AVAILABLE = bool(_BASSMASTER187_TESLALOGGER_ENDPOINT)
_BASSMASTER187_TESLALOGGER_IMPORT_ERROR = None if _BASSMASTER187_TESLALOGGER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bassmaster187/TeslaLogger adapter"
)


_logger = logging.getLogger("oktimas.bassmaster187_teslalogger")


def is_bassmaster187_teslalogger_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BASSMASTER187_TESLALOGGER_AVAILABLE


def bassmaster187_teslalogger_memory_add(text: str, namespace: str = "bassmaster187_teslalogger") -> str:
    """Store a note in the OKTIMAS memory layer under the bassmaster187/TeslaLogger namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bassmaster187_teslalogger_memory_search(query: str, namespace: str = "bassmaster187_teslalogger", k: int = 3) -> list:
    """Search OKTIMAS memory for bassmaster187/TeslaLogger notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bassmaster187_teslalogger_get_info() -> dict:
    """Return bassmaster187/TeslaLogger integration info for discovery/registry."""
    return {
        "name": "bassmaster187/TeslaLogger",
        "repo": "https://github.com/bassmaster187/TeslaLogger",
        "license": "unverified",
        "kind": "adapter",
        "available": _BASSMASTER187_TESLALOGGER_AVAILABLE,
        "load_error": _BASSMASTER187_TESLALOGGER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bassmaster187_teslalogger_available",
            "bassmaster187_teslalogger_memory_add",
            "bassmaster187_teslalogger_memory_search",
        ],
    }


__all__ = [
    "is_bassmaster187_teslalogger_available",
    "bassmaster187_teslalogger_memory_add",
    "bassmaster187_teslalogger_memory_search",
    "bassmaster187_teslalogger_get_info",
]

if _BASSMASTER187_TESLALOGGER_AVAILABLE:
    _logger.info("bassmaster187/TeslaLogger adapter configured")
else:
    _logger.debug("bassmaster187/TeslaLogger adapter not configured")
