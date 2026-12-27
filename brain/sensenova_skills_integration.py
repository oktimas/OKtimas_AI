"""SenseNova-Skills integration for OKTIMAS.

SenseNova-Skills (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/opensensenova/sensenova-skills

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SENSENOVA_SKILLS_URL',)
_SENSENOVA_SKILLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SENSENOVA_SKILLS_ENDPOINT = _val
        break
_SENSENOVA_SKILLS_AVAILABLE = bool(_SENSENOVA_SKILLS_ENDPOINT)
_SENSENOVA_SKILLS_IMPORT_ERROR = None if _SENSENOVA_SKILLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SenseNova-Skills adapter"
)


_logger = logging.getLogger("oktimas.sensenova_skills")


def is_sensenova_skills_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SENSENOVA_SKILLS_AVAILABLE


def sensenova_skills_memory_add(text: str, namespace: str = "sensenova_skills") -> str:
    """Store a note in the OKTIMAS memory layer under the SenseNova-Skills namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sensenova_skills_memory_search(query: str, namespace: str = "sensenova_skills", k: int = 3) -> list:
    """Search OKTIMAS memory for SenseNova-Skills notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sensenova_skills_get_info() -> dict:
    """Return SenseNova-Skills integration info for discovery/registry."""
    return {
        "name": "SenseNova-Skills",
        "repo": "https://github.com/opensensenova/sensenova-skills",
        "license": "unverified",
        "kind": "adapter",
        "available": _SENSENOVA_SKILLS_AVAILABLE,
        "load_error": _SENSENOVA_SKILLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sensenova_skills_available",
            "sensenova_skills_memory_add",
            "sensenova_skills_memory_search",
        ],
    }


__all__ = [
    "is_sensenova_skills_available",
    "sensenova_skills_memory_add",
    "sensenova_skills_memory_search",
    "sensenova_skills_get_info",
]

if _SENSENOVA_SKILLS_AVAILABLE:
    _logger.info("SenseNova-Skills adapter configured")
else:
    _logger.debug("SenseNova-Skills adapter not configured")
