"""opensleep/open-sleep integration for OKTIMAS.

opensleep/open-sleep (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/opensleep/open-sleep

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENSLEEP_OPEN_SLEEP_URL',)
_OPENSLEEP_OPEN_SLEEP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENSLEEP_OPEN_SLEEP_ENDPOINT = _val
        break
_OPENSLEEP_OPEN_SLEEP_AVAILABLE = bool(_OPENSLEEP_OPEN_SLEEP_ENDPOINT)
_OPENSLEEP_OPEN_SLEEP_IMPORT_ERROR = None if _OPENSLEEP_OPEN_SLEEP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the opensleep/open-sleep adapter"
)


_logger = logging.getLogger("oktimas.opensleep_open_sleep")


def is_opensleep_open_sleep_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENSLEEP_OPEN_SLEEP_AVAILABLE


def opensleep_open_sleep_memory_add(text: str, namespace: str = "opensleep_open_sleep") -> str:
    """Store a note in the OKTIMAS memory layer under the opensleep/open-sleep namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opensleep_open_sleep_memory_search(query: str, namespace: str = "opensleep_open_sleep", k: int = 3) -> list:
    """Search OKTIMAS memory for opensleep/open-sleep notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opensleep_open_sleep_get_info() -> dict:
    """Return opensleep/open-sleep integration info for discovery/registry."""
    return {
        "name": "opensleep/open-sleep",
        "repo": "https://github.com/opensleep/open-sleep",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENSLEEP_OPEN_SLEEP_AVAILABLE,
        "load_error": _OPENSLEEP_OPEN_SLEEP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opensleep_open_sleep_available",
            "opensleep_open_sleep_memory_add",
            "opensleep_open_sleep_memory_search",
        ],
    }


__all__ = [
    "is_opensleep_open_sleep_available",
    "opensleep_open_sleep_memory_add",
    "opensleep_open_sleep_memory_search",
    "opensleep_open_sleep_get_info",
]

if _OPENSLEEP_OPEN_SLEEP_AVAILABLE:
    _logger.info("opensleep/open-sleep adapter configured")
else:
    _logger.debug("opensleep/open-sleep adapter not configured")
