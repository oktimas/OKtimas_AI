"""HumanoidVerse integration for OKTIMAS.

HumanoidVerse (unverified) [540] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/LeCAR-Lab/HumanoidVerse

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HUMANOIDVERSE_URL',)
_HUMANOIDVERSE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HUMANOIDVERSE_ENDPOINT = _val
        break
_HUMANOIDVERSE_AVAILABLE = bool(_HUMANOIDVERSE_ENDPOINT)
_HUMANOIDVERSE_IMPORT_ERROR = None if _HUMANOIDVERSE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the HumanoidVerse adapter"
)


_logger = logging.getLogger("oktimas.humanoidverse")


def is_humanoidverse_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HUMANOIDVERSE_AVAILABLE


def humanoidverse_memory_add(text: str, namespace: str = "humanoidverse") -> str:
    """Store a note in the OKTIMAS memory layer under the HumanoidVerse namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def humanoidverse_memory_search(query: str, namespace: str = "humanoidverse", k: int = 3) -> list:
    """Search OKTIMAS memory for HumanoidVerse notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def humanoidverse_get_info() -> dict:
    """Return HumanoidVerse integration info for discovery/registry."""
    return {
        "name": "HumanoidVerse",
        "repo": "https://github.com/LeCAR-Lab/HumanoidVerse",
        "license": "unverified",
        "kind": "adapter",
        "available": _HUMANOIDVERSE_AVAILABLE,
        "load_error": _HUMANOIDVERSE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_humanoidverse_available",
            "humanoidverse_memory_add",
            "humanoidverse_memory_search",
        ],
    }


__all__ = [
    "is_humanoidverse_available",
    "humanoidverse_memory_add",
    "humanoidverse_memory_search",
    "humanoidverse_get_info",
]

if _HUMANOIDVERSE_AVAILABLE:
    _logger.info("HumanoidVerse adapter configured")
else:
    _logger.debug("HumanoidVerse adapter not configured")
