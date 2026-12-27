"""Screenshot-to-code integration for OKTIMAS.

Screenshot-to-code (license NOASSERTION) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/emilwallner/screenshot-to-code

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EMILWALLNER_SCREENSHOT_TO_CODE_URL',)
_EMILWALLNER_SCREENSHOT_TO_CODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EMILWALLNER_SCREENSHOT_TO_CODE_ENDPOINT = _val
        break
_EMILWALLNER_SCREENSHOT_TO_CODE_AVAILABLE = bool(_EMILWALLNER_SCREENSHOT_TO_CODE_ENDPOINT)
_EMILWALLNER_SCREENSHOT_TO_CODE_IMPORT_ERROR = None if _EMILWALLNER_SCREENSHOT_TO_CODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Screenshot-to-code adapter"
)


_logger = logging.getLogger("oktimas.emilwallner_screenshot_to_code")


def is_emilwallner_screenshot_to_code_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EMILWALLNER_SCREENSHOT_TO_CODE_AVAILABLE


def emilwallner_screenshot_to_code_memory_add(text: str, namespace: str = "emilwallner_screenshot_to_code") -> str:
    """Store a note in the OKTIMAS memory layer under the Screenshot-to-code namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def emilwallner_screenshot_to_code_memory_search(query: str, namespace: str = "emilwallner_screenshot_to_code", k: int = 3) -> list:
    """Search OKTIMAS memory for Screenshot-to-code notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def emilwallner_screenshot_to_code_get_info() -> dict:
    """Return Screenshot-to-code integration info for discovery/registry."""
    return {
        "name": "Screenshot-to-code",
        "repo": "https://github.com/emilwallner/screenshot-to-code",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _EMILWALLNER_SCREENSHOT_TO_CODE_AVAILABLE,
        "load_error": _EMILWALLNER_SCREENSHOT_TO_CODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_emilwallner_screenshot_to_code_available",
            "emilwallner_screenshot_to_code_memory_add",
            "emilwallner_screenshot_to_code_memory_search",
        ],
    }


__all__ = [
    "is_emilwallner_screenshot_to_code_available",
    "emilwallner_screenshot_to_code_memory_add",
    "emilwallner_screenshot_to_code_memory_search",
    "emilwallner_screenshot_to_code_get_info",
]

if _EMILWALLNER_SCREENSHOT_TO_CODE_AVAILABLE:
    _logger.info("Screenshot-to-code adapter configured")
else:
    _logger.debug("Screenshot-to-code adapter not configured")
