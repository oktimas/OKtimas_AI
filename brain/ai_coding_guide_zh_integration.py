"""AI-Coding-Guide-Zh integration for OKTIMAS.

AI-Coding-Guide-Zh (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kimyx0207/ai-coding-guide-zh

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AI_CODING_GUIDE_ZH_URL',)
_AI_CODING_GUIDE_ZH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AI_CODING_GUIDE_ZH_ENDPOINT = _val
        break
_AI_CODING_GUIDE_ZH_AVAILABLE = bool(_AI_CODING_GUIDE_ZH_ENDPOINT)
_AI_CODING_GUIDE_ZH_IMPORT_ERROR = None if _AI_CODING_GUIDE_ZH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AI-Coding-Guide-Zh adapter"
)


_logger = logging.getLogger("oktimas.ai_coding_guide_zh")


def is_ai_coding_guide_zh_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AI_CODING_GUIDE_ZH_AVAILABLE


def ai_coding_guide_zh_memory_add(text: str, namespace: str = "ai_coding_guide_zh") -> str:
    """Store a note in the OKTIMAS memory layer under the AI-Coding-Guide-Zh namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ai_coding_guide_zh_memory_search(query: str, namespace: str = "ai_coding_guide_zh", k: int = 3) -> list:
    """Search OKTIMAS memory for AI-Coding-Guide-Zh notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ai_coding_guide_zh_get_info() -> dict:
    """Return AI-Coding-Guide-Zh integration info for discovery/registry."""
    return {
        "name": "AI-Coding-Guide-Zh",
        "repo": "https://github.com/kimyx0207/ai-coding-guide-zh",
        "license": "unverified",
        "kind": "adapter",
        "available": _AI_CODING_GUIDE_ZH_AVAILABLE,
        "load_error": _AI_CODING_GUIDE_ZH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ai_coding_guide_zh_available",
            "ai_coding_guide_zh_memory_add",
            "ai_coding_guide_zh_memory_search",
        ],
    }


__all__ = [
    "is_ai_coding_guide_zh_available",
    "ai_coding_guide_zh_memory_add",
    "ai_coding_guide_zh_memory_search",
    "ai_coding_guide_zh_get_info",
]

if _AI_CODING_GUIDE_ZH_AVAILABLE:
    _logger.info("AI-Coding-Guide-Zh adapter configured")
else:
    _logger.debug("AI-Coding-Guide-Zh adapter not configured")
