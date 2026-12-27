"""agilescientific/welly integration for OKTIMAS.

agilescientific/welly (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/agilescientific/welly

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGILESCIENTIFIC_WELLY_URL',)
_AGILESCIENTIFIC_WELLY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGILESCIENTIFIC_WELLY_ENDPOINT = _val
        break
_AGILESCIENTIFIC_WELLY_AVAILABLE = bool(_AGILESCIENTIFIC_WELLY_ENDPOINT)
_AGILESCIENTIFIC_WELLY_IMPORT_ERROR = None if _AGILESCIENTIFIC_WELLY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agilescientific/welly adapter"
)


_logger = logging.getLogger("oktimas.agilescientific_welly")


def is_agilescientific_welly_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGILESCIENTIFIC_WELLY_AVAILABLE


def agilescientific_welly_memory_add(text: str, namespace: str = "agilescientific_welly") -> str:
    """Store a note in the OKTIMAS memory layer under the agilescientific/welly namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agilescientific_welly_memory_search(query: str, namespace: str = "agilescientific_welly", k: int = 3) -> list:
    """Search OKTIMAS memory for agilescientific/welly notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agilescientific_welly_get_info() -> dict:
    """Return agilescientific/welly integration info for discovery/registry."""
    return {
        "name": "agilescientific/welly",
        "repo": "https://github.com/agilescientific/welly",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGILESCIENTIFIC_WELLY_AVAILABLE,
        "load_error": _AGILESCIENTIFIC_WELLY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agilescientific_welly_available",
            "agilescientific_welly_memory_add",
            "agilescientific_welly_memory_search",
        ],
    }


__all__ = [
    "is_agilescientific_welly_available",
    "agilescientific_welly_memory_add",
    "agilescientific_welly_memory_search",
    "agilescientific_welly_get_info",
]

if _AGILESCIENTIFIC_WELLY_AVAILABLE:
    _logger.info("agilescientific/welly adapter configured")
else:
    _logger.debug("agilescientific/welly adapter not configured")
