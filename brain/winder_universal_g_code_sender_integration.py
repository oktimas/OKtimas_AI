"""winder/Universal-G-Code-Sender integration for OKTIMAS.

winder/Universal-G-Code-Sender (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/winder/universal-g-code-sender

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WINDER_UNIVERSAL_G_CODE_SENDER_URL',)
_WINDER_UNIVERSAL_G_CODE_SENDER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WINDER_UNIVERSAL_G_CODE_SENDER_ENDPOINT = _val
        break
_WINDER_UNIVERSAL_G_CODE_SENDER_AVAILABLE = bool(_WINDER_UNIVERSAL_G_CODE_SENDER_ENDPOINT)
_WINDER_UNIVERSAL_G_CODE_SENDER_IMPORT_ERROR = None if _WINDER_UNIVERSAL_G_CODE_SENDER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the winder/Universal-G-Code-Sender adapter"
)


_logger = logging.getLogger("oktimas.winder_universal_g_code_sender")


def is_winder_universal_g_code_sender_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WINDER_UNIVERSAL_G_CODE_SENDER_AVAILABLE


def winder_universal_g_code_sender_memory_add(text: str, namespace: str = "winder_universal_g_code_sender") -> str:
    """Store a note in the OKTIMAS memory layer under the winder/Universal-G-Code-Sender namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def winder_universal_g_code_sender_memory_search(query: str, namespace: str = "winder_universal_g_code_sender", k: int = 3) -> list:
    """Search OKTIMAS memory for winder/Universal-G-Code-Sender notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def winder_universal_g_code_sender_get_info() -> dict:
    """Return winder/Universal-G-Code-Sender integration info for discovery/registry."""
    return {
        "name": "winder/Universal-G-Code-Sender",
        "repo": "https://github.com/winder/universal-g-code-sender",
        "license": "unverified",
        "kind": "adapter",
        "available": _WINDER_UNIVERSAL_G_CODE_SENDER_AVAILABLE,
        "load_error": _WINDER_UNIVERSAL_G_CODE_SENDER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_winder_universal_g_code_sender_available",
            "winder_universal_g_code_sender_memory_add",
            "winder_universal_g_code_sender_memory_search",
        ],
    }


__all__ = [
    "is_winder_universal_g_code_sender_available",
    "winder_universal_g_code_sender_memory_add",
    "winder_universal_g_code_sender_memory_search",
    "winder_universal_g_code_sender_get_info",
]

if _WINDER_UNIVERSAL_G_CODE_SENDER_AVAILABLE:
    _logger.info("winder/Universal-G-Code-Sender adapter configured")
else:
    _logger.debug("winder/Universal-G-Code-Sender adapter not configured")
