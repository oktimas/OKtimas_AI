"""ai-system-design-guide integration for OKTIMAS.

ai-system-design-guide (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ombharatiya/ai-system-design-guide

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AI_SYSTEM_DESIGN_GUIDE_URL',)
_AI_SYSTEM_DESIGN_GUIDE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AI_SYSTEM_DESIGN_GUIDE_ENDPOINT = _val
        break
_AI_SYSTEM_DESIGN_GUIDE_AVAILABLE = bool(_AI_SYSTEM_DESIGN_GUIDE_ENDPOINT)
_AI_SYSTEM_DESIGN_GUIDE_IMPORT_ERROR = None if _AI_SYSTEM_DESIGN_GUIDE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ai-system-design-guide adapter"
)


_logger = logging.getLogger("oktimas.ai_system_design_guide")


def is_ai_system_design_guide_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AI_SYSTEM_DESIGN_GUIDE_AVAILABLE


def ai_system_design_guide_memory_add(text: str, namespace: str = "ai_system_design_guide") -> str:
    """Store a note in the OKTIMAS memory layer under the ai-system-design-guide namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ai_system_design_guide_memory_search(query: str, namespace: str = "ai_system_design_guide", k: int = 3) -> list:
    """Search OKTIMAS memory for ai-system-design-guide notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ai_system_design_guide_get_info() -> dict:
    """Return ai-system-design-guide integration info for discovery/registry."""
    return {
        "name": "ai-system-design-guide",
        "repo": "https://github.com/ombharatiya/ai-system-design-guide",
        "license": "unverified",
        "kind": "adapter",
        "available": _AI_SYSTEM_DESIGN_GUIDE_AVAILABLE,
        "load_error": _AI_SYSTEM_DESIGN_GUIDE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ai_system_design_guide_available",
            "ai_system_design_guide_memory_add",
            "ai_system_design_guide_memory_search",
        ],
    }


__all__ = [
    "is_ai_system_design_guide_available",
    "ai_system_design_guide_memory_add",
    "ai_system_design_guide_memory_search",
    "ai_system_design_guide_get_info",
]

if _AI_SYSTEM_DESIGN_GUIDE_AVAILABLE:
    _logger.info("ai-system-design-guide adapter configured")
else:
    _logger.debug("ai-system-design-guide adapter not configured")
