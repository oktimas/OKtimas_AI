"""voicebox integration for OKTIMAS.

voicebox (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jamiepine/voicebox

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VOICEBOX_URL',)
_VOICEBOX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VOICEBOX_ENDPOINT = _val
        break
_VOICEBOX_AVAILABLE = bool(_VOICEBOX_ENDPOINT)
_VOICEBOX_IMPORT_ERROR = None if _VOICEBOX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the voicebox adapter"
)


_logger = logging.getLogger("oktimas.voicebox")


def is_voicebox_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VOICEBOX_AVAILABLE


def voicebox_memory_add(text: str, namespace: str = "voicebox") -> str:
    """Store a note in the OKTIMAS memory layer under the voicebox namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def voicebox_memory_search(query: str, namespace: str = "voicebox", k: int = 3) -> list:
    """Search OKTIMAS memory for voicebox notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def voicebox_get_info() -> dict:
    """Return voicebox integration info for discovery/registry."""
    return {
        "name": "voicebox",
        "repo": "https://github.com/jamiepine/voicebox",
        "license": "unverified",
        "kind": "adapter",
        "available": _VOICEBOX_AVAILABLE,
        "load_error": _VOICEBOX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_voicebox_available",
            "voicebox_memory_add",
            "voicebox_memory_search",
        ],
    }


__all__ = [
    "is_voicebox_available",
    "voicebox_memory_add",
    "voicebox_memory_search",
    "voicebox_get_info",
]

if _VOICEBOX_AVAILABLE:
    _logger.info("voicebox adapter configured")
else:
    _logger.debug("voicebox adapter not configured")
