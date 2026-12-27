"""agilescientific/bruges integration for OKTIMAS.

agilescientific/bruges (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/agilescientific/bruges

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGILESCIENTIFIC_BRUGES_URL',)
_AGILESCIENTIFIC_BRUGES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGILESCIENTIFIC_BRUGES_ENDPOINT = _val
        break
_AGILESCIENTIFIC_BRUGES_AVAILABLE = bool(_AGILESCIENTIFIC_BRUGES_ENDPOINT)
_AGILESCIENTIFIC_BRUGES_IMPORT_ERROR = None if _AGILESCIENTIFIC_BRUGES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agilescientific/bruges adapter"
)


_logger = logging.getLogger("oktimas.agilescientific_bruges")


def is_agilescientific_bruges_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGILESCIENTIFIC_BRUGES_AVAILABLE


def agilescientific_bruges_memory_add(text: str, namespace: str = "agilescientific_bruges") -> str:
    """Store a note in the OKTIMAS memory layer under the agilescientific/bruges namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agilescientific_bruges_memory_search(query: str, namespace: str = "agilescientific_bruges", k: int = 3) -> list:
    """Search OKTIMAS memory for agilescientific/bruges notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agilescientific_bruges_get_info() -> dict:
    """Return agilescientific/bruges integration info for discovery/registry."""
    return {
        "name": "agilescientific/bruges",
        "repo": "https://github.com/agilescientific/bruges",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGILESCIENTIFIC_BRUGES_AVAILABLE,
        "load_error": _AGILESCIENTIFIC_BRUGES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agilescientific_bruges_available",
            "agilescientific_bruges_memory_add",
            "agilescientific_bruges_memory_search",
        ],
    }


__all__ = [
    "is_agilescientific_bruges_available",
    "agilescientific_bruges_memory_add",
    "agilescientific_bruges_memory_search",
    "agilescientific_bruges_get_info",
]

if _AGILESCIENTIFIC_BRUGES_AVAILABLE:
    _logger.info("agilescientific/bruges adapter configured")
else:
    _logger.debug("agilescientific/bruges adapter not configured")
