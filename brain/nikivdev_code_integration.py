"""code integration for OKTIMAS.

code (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nikivdev/code

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NIKIVDEV_CODE_URL',)
_NIKIVDEV_CODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NIKIVDEV_CODE_ENDPOINT = _val
        break
_NIKIVDEV_CODE_AVAILABLE = bool(_NIKIVDEV_CODE_ENDPOINT)
_NIKIVDEV_CODE_IMPORT_ERROR = None if _NIKIVDEV_CODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the code adapter"
)


_logger = logging.getLogger("oktimas.nikivdev_code")


def is_nikivdev_code_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NIKIVDEV_CODE_AVAILABLE


def nikivdev_code_memory_add(text: str, namespace: str = "nikivdev_code") -> str:
    """Store a note in the OKTIMAS memory layer under the code namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nikivdev_code_memory_search(query: str, namespace: str = "nikivdev_code", k: int = 3) -> list:
    """Search OKTIMAS memory for code notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nikivdev_code_get_info() -> dict:
    """Return code integration info for discovery/registry."""
    return {
        "name": "code",
        "repo": "https://github.com/nikivdev/code",
        "license": "MIT",
        "kind": "adapter",
        "available": _NIKIVDEV_CODE_AVAILABLE,
        "load_error": _NIKIVDEV_CODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nikivdev_code_available",
            "nikivdev_code_memory_add",
            "nikivdev_code_memory_search",
        ],
    }


__all__ = [
    "is_nikivdev_code_available",
    "nikivdev_code_memory_add",
    "nikivdev_code_memory_search",
    "nikivdev_code_get_info",
]

if _NIKIVDEV_CODE_AVAILABLE:
    _logger.info("code adapter configured")
else:
    _logger.debug("code adapter not configured")
