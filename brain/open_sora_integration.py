"""Open-Sora integration for OKTIMAS.

Open-Sora (unverified) [920] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hpcaitech/Open-Sora

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPEN_SORA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_SORA_ENDPOINT = _val
        break
_OPEN_SORA_AVAILABLE = bool(_OPEN_SORA_ENDPOINT)
_OPEN_SORA_IMPORT_ERROR = None if _OPEN_SORA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Open-Sora adapter"
)


_logger = logging.getLogger("oktimas.open_sora")


def is_open_sora_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_SORA_AVAILABLE


def open_sora_memory_add(text: str, namespace: str = "open_sora") -> str:
    """Store a note in the OKTIMAS memory layer under the Open-Sora namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_sora_memory_search(query: str, namespace: str = "open_sora", k: int = 3) -> list:
    """Search OKTIMAS memory for Open-Sora notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_sora_get_info() -> dict:
    """Return Open-Sora integration info for discovery/registry."""
    return {
        "name": "Open-Sora",
        "repo": "https://github.com/hpcaitech/Open-Sora",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPEN_SORA_AVAILABLE,
        "load_error": _OPEN_SORA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_sora_available",
            "open_sora_memory_add",
            "open_sora_memory_search",
        ],
    }


__all__ = [
    "is_open_sora_available",
    "open_sora_memory_add",
    "open_sora_memory_search",
    "open_sora_get_info",
]

if _OPEN_SORA_AVAILABLE:
    _logger.info("Open-Sora adapter configured")
else:
    _logger.debug("Open-Sora adapter not configured")
