"""SkillEvaluator integration for OKTIMAS.

SkillEvaluator (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NVIDIA/SkillEvaluator

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SKILLEVALUATOR_URL',)
_SKILLEVALUATOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SKILLEVALUATOR_ENDPOINT = _val
        break
_SKILLEVALUATOR_AVAILABLE = bool(_SKILLEVALUATOR_ENDPOINT)
_SKILLEVALUATOR_IMPORT_ERROR = None if _SKILLEVALUATOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SkillEvaluator adapter"
)


_logger = logging.getLogger("oktimas.skillevaluator")


def is_skillevaluator_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SKILLEVALUATOR_AVAILABLE


def skillevaluator_memory_add(text: str, namespace: str = "skillevaluator") -> str:
    """Store a note in the OKTIMAS memory layer under the SkillEvaluator namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def skillevaluator_memory_search(query: str, namespace: str = "skillevaluator", k: int = 3) -> list:
    """Search OKTIMAS memory for SkillEvaluator notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def skillevaluator_get_info() -> dict:
    """Return SkillEvaluator integration info for discovery/registry."""
    return {
        "name": "SkillEvaluator",
        "repo": "https://github.com/NVIDIA/SkillEvaluator",
        "license": "unverified",
        "kind": "adapter",
        "available": _SKILLEVALUATOR_AVAILABLE,
        "load_error": _SKILLEVALUATOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_skillevaluator_available",
            "skillevaluator_memory_add",
            "skillevaluator_memory_search",
        ],
    }


__all__ = [
    "is_skillevaluator_available",
    "skillevaluator_memory_add",
    "skillevaluator_memory_search",
    "skillevaluator_get_info",
]

if _SKILLEVALUATOR_AVAILABLE:
    _logger.info("SkillEvaluator adapter configured")
else:
    _logger.debug("SkillEvaluator adapter not configured")
