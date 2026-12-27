"""ManiSkill integration for OKTIMAS.

ManiSkill (unverified) [526] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mani-skill/ManiSkill

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MANISKILL_URL',)
_MANISKILL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MANISKILL_ENDPOINT = _val
        break
_MANISKILL_AVAILABLE = bool(_MANISKILL_ENDPOINT)
_MANISKILL_IMPORT_ERROR = None if _MANISKILL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ManiSkill adapter"
)


_logger = logging.getLogger("oktimas.maniskill")


def is_maniskill_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MANISKILL_AVAILABLE


def maniskill_memory_add(text: str, namespace: str = "maniskill") -> str:
    """Store a note in the OKTIMAS memory layer under the ManiSkill namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def maniskill_memory_search(query: str, namespace: str = "maniskill", k: int = 3) -> list:
    """Search OKTIMAS memory for ManiSkill notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def maniskill_get_info() -> dict:
    """Return ManiSkill integration info for discovery/registry."""
    return {
        "name": "ManiSkill",
        "repo": "https://github.com/mani-skill/ManiSkill",
        "license": "unverified",
        "kind": "adapter",
        "available": _MANISKILL_AVAILABLE,
        "load_error": _MANISKILL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_maniskill_available",
            "maniskill_memory_add",
            "maniskill_memory_search",
        ],
    }


__all__ = [
    "is_maniskill_available",
    "maniskill_memory_add",
    "maniskill_memory_search",
    "maniskill_get_info",
]

if _MANISKILL_AVAILABLE:
    _logger.info("ManiSkill adapter configured")
else:
    _logger.debug("ManiSkill adapter not configured")
