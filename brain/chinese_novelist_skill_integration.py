"""chinese-novelist-skill integration for OKTIMAS.

chinese-novelist-skill (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/penglonghuang/chinese-novelist-skill

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHINESE_NOVELIST_SKILL_URL',)
_CHINESE_NOVELIST_SKILL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHINESE_NOVELIST_SKILL_ENDPOINT = _val
        break
_CHINESE_NOVELIST_SKILL_AVAILABLE = bool(_CHINESE_NOVELIST_SKILL_ENDPOINT)
_CHINESE_NOVELIST_SKILL_IMPORT_ERROR = None if _CHINESE_NOVELIST_SKILL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the chinese-novelist-skill adapter"
)


_logger = logging.getLogger("oktimas.chinese_novelist_skill")


def is_chinese_novelist_skill_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHINESE_NOVELIST_SKILL_AVAILABLE


def chinese_novelist_skill_memory_add(text: str, namespace: str = "chinese_novelist_skill") -> str:
    """Store a note in the OKTIMAS memory layer under the chinese-novelist-skill namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chinese_novelist_skill_memory_search(query: str, namespace: str = "chinese_novelist_skill", k: int = 3) -> list:
    """Search OKTIMAS memory for chinese-novelist-skill notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chinese_novelist_skill_get_info() -> dict:
    """Return chinese-novelist-skill integration info for discovery/registry."""
    return {
        "name": "chinese-novelist-skill",
        "repo": "https://github.com/penglonghuang/chinese-novelist-skill",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHINESE_NOVELIST_SKILL_AVAILABLE,
        "load_error": _CHINESE_NOVELIST_SKILL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chinese_novelist_skill_available",
            "chinese_novelist_skill_memory_add",
            "chinese_novelist_skill_memory_search",
        ],
    }


__all__ = [
    "is_chinese_novelist_skill_available",
    "chinese_novelist_skill_memory_add",
    "chinese_novelist_skill_memory_search",
    "chinese_novelist_skill_get_info",
]

if _CHINESE_NOVELIST_SKILL_AVAILABLE:
    _logger.info("chinese-novelist-skill adapter configured")
else:
    _logger.debug("chinese-novelist-skill adapter not configured")
