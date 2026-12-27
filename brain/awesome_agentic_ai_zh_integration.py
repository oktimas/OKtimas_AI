"""awesome-agentic-ai-zh integration for OKTIMAS.

awesome-agentic-ai-zh (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wenyuchiou/awesome-agentic-ai-zh

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AWESOME_AGENTIC_AI_ZH_URL',)
_AWESOME_AGENTIC_AI_ZH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_AGENTIC_AI_ZH_ENDPOINT = _val
        break
_AWESOME_AGENTIC_AI_ZH_AVAILABLE = bool(_AWESOME_AGENTIC_AI_ZH_ENDPOINT)
_AWESOME_AGENTIC_AI_ZH_IMPORT_ERROR = None if _AWESOME_AGENTIC_AI_ZH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the awesome-agentic-ai-zh adapter"
)


_logger = logging.getLogger("oktimas.awesome_agentic_ai_zh")


def is_awesome_agentic_ai_zh_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_AGENTIC_AI_ZH_AVAILABLE


def awesome_agentic_ai_zh_memory_add(text: str, namespace: str = "awesome_agentic_ai_zh") -> str:
    """Store a note in the OKTIMAS memory layer under the awesome-agentic-ai-zh namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_agentic_ai_zh_memory_search(query: str, namespace: str = "awesome_agentic_ai_zh", k: int = 3) -> list:
    """Search OKTIMAS memory for awesome-agentic-ai-zh notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_agentic_ai_zh_get_info() -> dict:
    """Return awesome-agentic-ai-zh integration info for discovery/registry."""
    return {
        "name": "awesome-agentic-ai-zh",
        "repo": "https://github.com/wenyuchiou/awesome-agentic-ai-zh",
        "license": "unverified",
        "kind": "adapter",
        "available": _AWESOME_AGENTIC_AI_ZH_AVAILABLE,
        "load_error": _AWESOME_AGENTIC_AI_ZH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_agentic_ai_zh_available",
            "awesome_agentic_ai_zh_memory_add",
            "awesome_agentic_ai_zh_memory_search",
        ],
    }


__all__ = [
    "is_awesome_agentic_ai_zh_available",
    "awesome_agentic_ai_zh_memory_add",
    "awesome_agentic_ai_zh_memory_search",
    "awesome_agentic_ai_zh_get_info",
]

if _AWESOME_AGENTIC_AI_ZH_AVAILABLE:
    _logger.info("awesome-agentic-ai-zh adapter configured")
else:
    _logger.debug("awesome-agentic-ai-zh adapter not configured")
