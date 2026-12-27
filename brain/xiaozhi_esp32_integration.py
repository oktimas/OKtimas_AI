"""xiaozhi-esp32 integration for OKTIMAS.

xiaozhi-esp32 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/78/xiaozhi-esp32

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('XIAOZHI_ESP32_URL',)
_XIAOZHI_ESP32_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _XIAOZHI_ESP32_ENDPOINT = _val
        break
_XIAOZHI_ESP32_AVAILABLE = bool(_XIAOZHI_ESP32_ENDPOINT)
_XIAOZHI_ESP32_IMPORT_ERROR = None if _XIAOZHI_ESP32_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the xiaozhi-esp32 adapter"
)


_logger = logging.getLogger("oktimas.xiaozhi_esp32")


def is_xiaozhi_esp32_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _XIAOZHI_ESP32_AVAILABLE


def xiaozhi_esp32_memory_add(text: str, namespace: str = "xiaozhi_esp32") -> str:
    """Store a note in the OKTIMAS memory layer under the xiaozhi-esp32 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def xiaozhi_esp32_memory_search(query: str, namespace: str = "xiaozhi_esp32", k: int = 3) -> list:
    """Search OKTIMAS memory for xiaozhi-esp32 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def xiaozhi_esp32_get_info() -> dict:
    """Return xiaozhi-esp32 integration info for discovery/registry."""
    return {
        "name": "xiaozhi-esp32",
        "repo": "https://github.com/78/xiaozhi-esp32",
        "license": "unverified",
        "kind": "adapter",
        "available": _XIAOZHI_ESP32_AVAILABLE,
        "load_error": _XIAOZHI_ESP32_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_xiaozhi_esp32_available",
            "xiaozhi_esp32_memory_add",
            "xiaozhi_esp32_memory_search",
        ],
    }


__all__ = [
    "is_xiaozhi_esp32_available",
    "xiaozhi_esp32_memory_add",
    "xiaozhi_esp32_memory_search",
    "xiaozhi_esp32_get_info",
]

if _XIAOZHI_ESP32_AVAILABLE:
    _logger.info("xiaozhi-esp32 adapter configured")
else:
    _logger.debug("xiaozhi-esp32 adapter not configured")
