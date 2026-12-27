"""Open-TeleVision integration for OKTIMAS.

Open-TeleVision (unverified) [544] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenTeleVision/TeleVision

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPEN_TELEVISION_URL',)
_OPEN_TELEVISION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_TELEVISION_ENDPOINT = _val
        break
_OPEN_TELEVISION_AVAILABLE = bool(_OPEN_TELEVISION_ENDPOINT)
_OPEN_TELEVISION_IMPORT_ERROR = None if _OPEN_TELEVISION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Open-TeleVision adapter"
)


_logger = logging.getLogger("oktimas.open_television")


def is_open_television_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_TELEVISION_AVAILABLE


def open_television_memory_add(text: str, namespace: str = "open_television") -> str:
    """Store a note in the OKTIMAS memory layer under the Open-TeleVision namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_television_memory_search(query: str, namespace: str = "open_television", k: int = 3) -> list:
    """Search OKTIMAS memory for Open-TeleVision notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_television_get_info() -> dict:
    """Return Open-TeleVision integration info for discovery/registry."""
    return {
        "name": "Open-TeleVision",
        "repo": "https://github.com/OpenTeleVision/TeleVision",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPEN_TELEVISION_AVAILABLE,
        "load_error": _OPEN_TELEVISION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_television_available",
            "open_television_memory_add",
            "open_television_memory_search",
        ],
    }


__all__ = [
    "is_open_television_available",
    "open_television_memory_add",
    "open_television_memory_search",
    "open_television_get_info",
]

if _OPEN_TELEVISION_AVAILABLE:
    _logger.info("Open-TeleVision adapter configured")
else:
    _logger.debug("Open-TeleVision adapter not configured")
