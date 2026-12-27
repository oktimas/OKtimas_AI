"""zxing-cpp/zxing-cpp integration for OKTIMAS.

zxing-cpp/zxing-cpp (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zxing-cpp/zxing-cpp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ZXING_CPP_ZXING_CPP_URL',)
_ZXING_CPP_ZXING_CPP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZXING_CPP_ZXING_CPP_ENDPOINT = _val
        break
_ZXING_CPP_ZXING_CPP_AVAILABLE = bool(_ZXING_CPP_ZXING_CPP_ENDPOINT)
_ZXING_CPP_ZXING_CPP_IMPORT_ERROR = None if _ZXING_CPP_ZXING_CPP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the zxing-cpp/zxing-cpp adapter"
)


_logger = logging.getLogger("oktimas.zxing_cpp_zxing_cpp")


def is_zxing_cpp_zxing_cpp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZXING_CPP_ZXING_CPP_AVAILABLE


def zxing_cpp_zxing_cpp_memory_add(text: str, namespace: str = "zxing_cpp_zxing_cpp") -> str:
    """Store a note in the OKTIMAS memory layer under the zxing-cpp/zxing-cpp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zxing_cpp_zxing_cpp_memory_search(query: str, namespace: str = "zxing_cpp_zxing_cpp", k: int = 3) -> list:
    """Search OKTIMAS memory for zxing-cpp/zxing-cpp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zxing_cpp_zxing_cpp_get_info() -> dict:
    """Return zxing-cpp/zxing-cpp integration info for discovery/registry."""
    return {
        "name": "zxing-cpp/zxing-cpp",
        "repo": "https://github.com/zxing-cpp/zxing-cpp",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZXING_CPP_ZXING_CPP_AVAILABLE,
        "load_error": _ZXING_CPP_ZXING_CPP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zxing_cpp_zxing_cpp_available",
            "zxing_cpp_zxing_cpp_memory_add",
            "zxing_cpp_zxing_cpp_memory_search",
        ],
    }


__all__ = [
    "is_zxing_cpp_zxing_cpp_available",
    "zxing_cpp_zxing_cpp_memory_add",
    "zxing_cpp_zxing_cpp_memory_search",
    "zxing_cpp_zxing_cpp_get_info",
]

if _ZXING_CPP_ZXING_CPP_AVAILABLE:
    _logger.info("zxing-cpp/zxing-cpp adapter configured")
else:
    _logger.debug("zxing-cpp/zxing-cpp adapter not configured")
