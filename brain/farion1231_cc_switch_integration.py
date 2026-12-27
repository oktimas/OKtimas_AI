"""cc-switch integration for OKTIMAS.

cc-switch (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/farion1231/cc-switch

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FARION1231_CC_SWITCH_URL',)
_FARION1231_CC_SWITCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FARION1231_CC_SWITCH_ENDPOINT = _val
        break
_FARION1231_CC_SWITCH_AVAILABLE = bool(_FARION1231_CC_SWITCH_ENDPOINT)
_FARION1231_CC_SWITCH_IMPORT_ERROR = None if _FARION1231_CC_SWITCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cc-switch adapter"
)


_logger = logging.getLogger("oktimas.farion1231_cc_switch")


def is_farion1231_cc_switch_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FARION1231_CC_SWITCH_AVAILABLE


def farion1231_cc_switch_memory_add(text: str, namespace: str = "farion1231_cc_switch") -> str:
    """Store a note in the OKTIMAS memory layer under the cc-switch namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def farion1231_cc_switch_memory_search(query: str, namespace: str = "farion1231_cc_switch", k: int = 3) -> list:
    """Search OKTIMAS memory for cc-switch notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def farion1231_cc_switch_get_info() -> dict:
    """Return cc-switch integration info for discovery/registry."""
    return {
        "name": "cc-switch",
        "repo": "https://github.com/farion1231/cc-switch",
        "license": "MIT",
        "kind": "adapter",
        "available": _FARION1231_CC_SWITCH_AVAILABLE,
        "load_error": _FARION1231_CC_SWITCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_farion1231_cc_switch_available",
            "farion1231_cc_switch_memory_add",
            "farion1231_cc_switch_memory_search",
        ],
    }


__all__ = [
    "is_farion1231_cc_switch_available",
    "farion1231_cc_switch_memory_add",
    "farion1231_cc_switch_memory_search",
    "farion1231_cc_switch_get_info",
]

if _FARION1231_CC_SWITCH_AVAILABLE:
    _logger.info("cc-switch adapter configured")
else:
    _logger.debug("cc-switch adapter not configured")
