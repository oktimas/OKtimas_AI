"""SkillOpt integration for OKTIMAS.

SkillOpt (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/SkillOpt

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SKILLOPT_URL',)
_SKILLOPT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SKILLOPT_ENDPOINT = _val
        break
_SKILLOPT_AVAILABLE = bool(_SKILLOPT_ENDPOINT)
_SKILLOPT_IMPORT_ERROR = None if _SKILLOPT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SkillOpt adapter"
)


_logger = logging.getLogger("oktimas.skillopt")


def is_skillopt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SKILLOPT_AVAILABLE


def skillopt_memory_add(text: str, namespace: str = "skillopt") -> str:
    """Store a note in the OKTIMAS memory layer under the SkillOpt namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def skillopt_memory_search(query: str, namespace: str = "skillopt", k: int = 3) -> list:
    """Search OKTIMAS memory for SkillOpt notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def skillopt_get_info() -> dict:
    """Return SkillOpt integration info for discovery/registry."""
    return {
        "name": "SkillOpt",
        "repo": "https://github.com/microsoft/SkillOpt",
        "license": "unverified",
        "kind": "adapter",
        "available": _SKILLOPT_AVAILABLE,
        "load_error": _SKILLOPT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_skillopt_available",
            "skillopt_memory_add",
            "skillopt_memory_search",
        ],
    }


__all__ = [
    "is_skillopt_available",
    "skillopt_memory_add",
    "skillopt_memory_search",
    "skillopt_get_info",
]

if _SKILLOPT_AVAILABLE:
    _logger.info("SkillOpt adapter configured")
else:
    _logger.debug("SkillOpt adapter not configured")
