"""go2rtc integration for OKTIMAS.

go2rtc (unverified) [124] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/AlexxIT/go2rtc

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GO2RTC_URL',)
_GO2RTC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GO2RTC_ENDPOINT = _val
        break
_GO2RTC_AVAILABLE = bool(_GO2RTC_ENDPOINT)
_GO2RTC_IMPORT_ERROR = None if _GO2RTC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the go2rtc adapter"
)


_logger = logging.getLogger("oktimas.go2rtc")


def is_go2rtc_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GO2RTC_AVAILABLE


def go2rtc_memory_add(text: str, namespace: str = "go2rtc") -> str:
    """Store a note in the OKTIMAS memory layer under the go2rtc namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def go2rtc_memory_search(query: str, namespace: str = "go2rtc", k: int = 3) -> list:
    """Search OKTIMAS memory for go2rtc notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def go2rtc_get_info() -> dict:
    """Return go2rtc integration info for discovery/registry."""
    return {
        "name": "go2rtc",
        "repo": "https://github.com/AlexxIT/go2rtc",
        "license": "unverified",
        "kind": "adapter",
        "available": _GO2RTC_AVAILABLE,
        "load_error": _GO2RTC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_go2rtc_available",
            "go2rtc_memory_add",
            "go2rtc_memory_search",
        ],
    }


__all__ = [
    "is_go2rtc_available",
    "go2rtc_memory_add",
    "go2rtc_memory_search",
    "go2rtc_get_info",
]

if _GO2RTC_AVAILABLE:
    _logger.info("go2rtc adapter configured")
else:
    _logger.debug("go2rtc adapter not configured")
