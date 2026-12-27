"""kazuhikoarase/qrcode-generator integration for OKTIMAS.

kazuhikoarase/qrcode-generator (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kazuhikoarase/qrcode-generator

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KAZUHIKOARASE_QRCODE_GENERATOR_URL',)
_KAZUHIKOARASE_QRCODE_GENERATOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KAZUHIKOARASE_QRCODE_GENERATOR_ENDPOINT = _val
        break
_KAZUHIKOARASE_QRCODE_GENERATOR_AVAILABLE = bool(_KAZUHIKOARASE_QRCODE_GENERATOR_ENDPOINT)
_KAZUHIKOARASE_QRCODE_GENERATOR_IMPORT_ERROR = None if _KAZUHIKOARASE_QRCODE_GENERATOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kazuhikoarase/qrcode-generator adapter"
)


_logger = logging.getLogger("oktimas.kazuhikoarase_qrcode_generator")


def is_kazuhikoarase_qrcode_generator_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KAZUHIKOARASE_QRCODE_GENERATOR_AVAILABLE


def kazuhikoarase_qrcode_generator_memory_add(text: str, namespace: str = "kazuhikoarase_qrcode_generator") -> str:
    """Store a note in the OKTIMAS memory layer under the kazuhikoarase/qrcode-generator namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kazuhikoarase_qrcode_generator_memory_search(query: str, namespace: str = "kazuhikoarase_qrcode_generator", k: int = 3) -> list:
    """Search OKTIMAS memory for kazuhikoarase/qrcode-generator notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kazuhikoarase_qrcode_generator_get_info() -> dict:
    """Return kazuhikoarase/qrcode-generator integration info for discovery/registry."""
    return {
        "name": "kazuhikoarase/qrcode-generator",
        "repo": "https://github.com/kazuhikoarase/qrcode-generator",
        "license": "unverified",
        "kind": "adapter",
        "available": _KAZUHIKOARASE_QRCODE_GENERATOR_AVAILABLE,
        "load_error": _KAZUHIKOARASE_QRCODE_GENERATOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kazuhikoarase_qrcode_generator_available",
            "kazuhikoarase_qrcode_generator_memory_add",
            "kazuhikoarase_qrcode_generator_memory_search",
        ],
    }


__all__ = [
    "is_kazuhikoarase_qrcode_generator_available",
    "kazuhikoarase_qrcode_generator_memory_add",
    "kazuhikoarase_qrcode_generator_memory_search",
    "kazuhikoarase_qrcode_generator_get_info",
]

if _KAZUHIKOARASE_QRCODE_GENERATOR_AVAILABLE:
    _logger.info("kazuhikoarase/qrcode-generator adapter configured")
else:
    _logger.debug("kazuhikoarase/qrcode-generator adapter not configured")
