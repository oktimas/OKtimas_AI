"""CopilotForXcode integration for OKTIMAS.

CopilotForXcode (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/github/CopilotForXcode

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COPILOTFORXCODE_URL',)
_COPILOTFORXCODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COPILOTFORXCODE_ENDPOINT = _val
        break
_COPILOTFORXCODE_AVAILABLE = bool(_COPILOTFORXCODE_ENDPOINT)
_COPILOTFORXCODE_IMPORT_ERROR = None if _COPILOTFORXCODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CopilotForXcode adapter"
)


_logger = logging.getLogger("oktimas.copilotforxcode")


def is_copilotforxcode_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COPILOTFORXCODE_AVAILABLE


def copilotforxcode_memory_add(text: str, namespace: str = "copilotforxcode") -> str:
    """Store a note in the OKTIMAS memory layer under the CopilotForXcode namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def copilotforxcode_memory_search(query: str, namespace: str = "copilotforxcode", k: int = 3) -> list:
    """Search OKTIMAS memory for CopilotForXcode notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def copilotforxcode_get_info() -> dict:
    """Return CopilotForXcode integration info for discovery/registry."""
    return {
        "name": "CopilotForXcode",
        "repo": "https://github.com/github/CopilotForXcode",
        "license": "unverified",
        "kind": "adapter",
        "available": _COPILOTFORXCODE_AVAILABLE,
        "load_error": _COPILOTFORXCODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_copilotforxcode_available",
            "copilotforxcode_memory_add",
            "copilotforxcode_memory_search",
        ],
    }


__all__ = [
    "is_copilotforxcode_available",
    "copilotforxcode_memory_add",
    "copilotforxcode_memory_search",
    "copilotforxcode_get_info",
]

if _COPILOTFORXCODE_AVAILABLE:
    _logger.info("CopilotForXcode adapter configured")
else:
    _logger.debug("CopilotForXcode adapter not configured")
