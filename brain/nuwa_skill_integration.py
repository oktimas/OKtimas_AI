"""nuwa-skill integration for OKTIMAS.

nuwa-skill (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/alchaincyf/nuwa-skill

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NUWA_SKILL_URL',)
_NUWA_SKILL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NUWA_SKILL_ENDPOINT = _val
        break
_NUWA_SKILL_AVAILABLE = bool(_NUWA_SKILL_ENDPOINT)
_NUWA_SKILL_IMPORT_ERROR = None if _NUWA_SKILL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nuwa-skill adapter"
)


_logger = logging.getLogger("oktimas.nuwa_skill")


def is_nuwa_skill_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NUWA_SKILL_AVAILABLE


def nuwa_skill_memory_add(text: str, namespace: str = "nuwa_skill") -> str:
    """Store a note in the OKTIMAS memory layer under the nuwa-skill namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nuwa_skill_memory_search(query: str, namespace: str = "nuwa_skill", k: int = 3) -> list:
    """Search OKTIMAS memory for nuwa-skill notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nuwa_skill_get_info() -> dict:
    """Return nuwa-skill integration info for discovery/registry."""
    return {
        "name": "nuwa-skill",
        "repo": "https://github.com/alchaincyf/nuwa-skill",
        "license": "unverified",
        "kind": "adapter",
        "available": _NUWA_SKILL_AVAILABLE,
        "load_error": _NUWA_SKILL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nuwa_skill_available",
            "nuwa_skill_memory_add",
            "nuwa_skill_memory_search",
        ],
    }


__all__ = [
    "is_nuwa_skill_available",
    "nuwa_skill_memory_add",
    "nuwa_skill_memory_search",
    "nuwa_skill_get_info",
]

if _NUWA_SKILL_AVAILABLE:
    _logger.info("nuwa-skill adapter configured")
else:
    _logger.debug("nuwa-skill adapter not configured")
