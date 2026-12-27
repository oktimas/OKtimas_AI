"""dashi-ppt-skill integration for OKTIMAS.

dashi-ppt-skill (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/chuspeeism/dashi-ppt-skill

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DASHI_PPT_SKILL_URL',)
_DASHI_PPT_SKILL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DASHI_PPT_SKILL_ENDPOINT = _val
        break
_DASHI_PPT_SKILL_AVAILABLE = bool(_DASHI_PPT_SKILL_ENDPOINT)
_DASHI_PPT_SKILL_IMPORT_ERROR = None if _DASHI_PPT_SKILL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dashi-ppt-skill adapter"
)


_logger = logging.getLogger("oktimas.dashi_ppt_skill")


def is_dashi_ppt_skill_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DASHI_PPT_SKILL_AVAILABLE


def dashi_ppt_skill_memory_add(text: str, namespace: str = "dashi_ppt_skill") -> str:
    """Store a note in the OKTIMAS memory layer under the dashi-ppt-skill namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dashi_ppt_skill_memory_search(query: str, namespace: str = "dashi_ppt_skill", k: int = 3) -> list:
    """Search OKTIMAS memory for dashi-ppt-skill notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dashi_ppt_skill_get_info() -> dict:
    """Return dashi-ppt-skill integration info for discovery/registry."""
    return {
        "name": "dashi-ppt-skill",
        "repo": "https://github.com/chuspeeism/dashi-ppt-skill",
        "license": "unverified",
        "kind": "adapter",
        "available": _DASHI_PPT_SKILL_AVAILABLE,
        "load_error": _DASHI_PPT_SKILL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dashi_ppt_skill_available",
            "dashi_ppt_skill_memory_add",
            "dashi_ppt_skill_memory_search",
        ],
    }


__all__ = [
    "is_dashi_ppt_skill_available",
    "dashi_ppt_skill_memory_add",
    "dashi_ppt_skill_memory_search",
    "dashi_ppt_skill_get_info",
]

if _DASHI_PPT_SKILL_AVAILABLE:
    _logger.info("dashi-ppt-skill adapter configured")
else:
    _logger.debug("dashi-ppt-skill adapter not configured")
