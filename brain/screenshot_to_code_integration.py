"""screenshot-to-code integration for OKTIMAS.

screenshot-to-code (unverified) [464] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/abi/screenshot-to-code

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SCREENSHOT_TO_CODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SCREENSHOT_TO_CODE_ENDPOINT = _val
        break
_SCREENSHOT_TO_CODE_AVAILABLE = bool(_SCREENSHOT_TO_CODE_ENDPOINT)
_SCREENSHOT_TO_CODE_IMPORT_ERROR = None if _SCREENSHOT_TO_CODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the screenshot-to-code adapter"
)


_logger = logging.getLogger("oktimas.screenshot_to_code")


def is_screenshot_to_code_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SCREENSHOT_TO_CODE_AVAILABLE


def screenshot_to_code_memory_add(text: str, namespace: str = "screenshot_to_code") -> str:
    """Store a note in the OKTIMAS memory layer under the screenshot-to-code namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def screenshot_to_code_memory_search(query: str, namespace: str = "screenshot_to_code", k: int = 3) -> list:
    """Search OKTIMAS memory for screenshot-to-code notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def screenshot_to_code_get_info() -> dict:
    """Return screenshot-to-code integration info for discovery/registry."""
    return {
        "name": "screenshot-to-code",
        "repo": "https://github.com/abi/screenshot-to-code",
        "license": "unverified",
        "kind": "adapter",
        "available": _SCREENSHOT_TO_CODE_AVAILABLE,
        "load_error": _SCREENSHOT_TO_CODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_screenshot_to_code_available",
            "screenshot_to_code_memory_add",
            "screenshot_to_code_memory_search",
        ],
    }


__all__ = [
    "is_screenshot_to_code_available",
    "screenshot_to_code_memory_add",
    "screenshot_to_code_memory_search",
    "screenshot_to_code_get_info",
]

if _SCREENSHOT_TO_CODE_AVAILABLE:
    _logger.info("screenshot-to-code adapter configured")
else:
    _logger.debug("screenshot-to-code adapter not configured")
