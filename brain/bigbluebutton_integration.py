"""BigBlueButton integration for OKTIMAS.

BigBlueButton (unverified) [696] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bigbluebutton/bigbluebutton

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_BIGBLUEBUTTON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BIGBLUEBUTTON_ENDPOINT = _val
        break
_BIGBLUEBUTTON_AVAILABLE = bool(_BIGBLUEBUTTON_ENDPOINT)
_BIGBLUEBUTTON_IMPORT_ERROR = None if _BIGBLUEBUTTON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BigBlueButton adapter"
)


_logger = logging.getLogger("oktimas.bigbluebutton")


def is_bigbluebutton_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BIGBLUEBUTTON_AVAILABLE


def bigbluebutton_memory_add(text: str, namespace: str = "bigbluebutton") -> str:
    """Store a note in the OKTIMAS memory layer under the BigBlueButton namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bigbluebutton_memory_search(query: str, namespace: str = "bigbluebutton", k: int = 3) -> list:
    """Search OKTIMAS memory for BigBlueButton notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bigbluebutton_get_info() -> dict:
    """Return BigBlueButton integration info for discovery/registry."""
    return {
        "name": "BigBlueButton",
        "repo": "https://github.com/bigbluebutton/bigbluebutton",
        "license": "unverified",
        "kind": "adapter",
        "available": _BIGBLUEBUTTON_AVAILABLE,
        "load_error": _BIGBLUEBUTTON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bigbluebutton_available",
            "bigbluebutton_memory_add",
            "bigbluebutton_memory_search",
        ],
    }


__all__ = [
    "is_bigbluebutton_available",
    "bigbluebutton_memory_add",
    "bigbluebutton_memory_search",
    "bigbluebutton_get_info",
]

if _BIGBLUEBUTTON_AVAILABLE:
    _logger.info("BigBlueButton adapter configured")
else:
    _logger.debug("BigBlueButton adapter not configured")
