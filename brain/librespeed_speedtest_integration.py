"""librespeed/speedtest integration for OKTIMAS.

librespeed/speedtest (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/librespeed/speedtest

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIBRESPEED_SPEEDTEST_URL',)
_LIBRESPEED_SPEEDTEST_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIBRESPEED_SPEEDTEST_ENDPOINT = _val
        break
_LIBRESPEED_SPEEDTEST_AVAILABLE = bool(_LIBRESPEED_SPEEDTEST_ENDPOINT)
_LIBRESPEED_SPEEDTEST_IMPORT_ERROR = None if _LIBRESPEED_SPEEDTEST_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the librespeed/speedtest adapter"
)


_logger = logging.getLogger("oktimas.librespeed_speedtest")


def is_librespeed_speedtest_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIBRESPEED_SPEEDTEST_AVAILABLE


def librespeed_speedtest_memory_add(text: str, namespace: str = "librespeed_speedtest") -> str:
    """Store a note in the OKTIMAS memory layer under the librespeed/speedtest namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def librespeed_speedtest_memory_search(query: str, namespace: str = "librespeed_speedtest", k: int = 3) -> list:
    """Search OKTIMAS memory for librespeed/speedtest notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def librespeed_speedtest_get_info() -> dict:
    """Return librespeed/speedtest integration info for discovery/registry."""
    return {
        "name": "librespeed/speedtest",
        "repo": "https://github.com/librespeed/speedtest",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIBRESPEED_SPEEDTEST_AVAILABLE,
        "load_error": _LIBRESPEED_SPEEDTEST_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_librespeed_speedtest_available",
            "librespeed_speedtest_memory_add",
            "librespeed_speedtest_memory_search",
        ],
    }


__all__ = [
    "is_librespeed_speedtest_available",
    "librespeed_speedtest_memory_add",
    "librespeed_speedtest_memory_search",
    "librespeed_speedtest_get_info",
]

if _LIBRESPEED_SPEEDTEST_AVAILABLE:
    _logger.info("librespeed/speedtest adapter configured")
else:
    _logger.debug("librespeed/speedtest adapter not configured")
