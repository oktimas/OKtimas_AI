"""AI-Red-Teaming-Playground-Labs integration for OKTIMAS.

AI-Red-Teaming-Playground-Labs (MIT) [121] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/AI-Red-Teaming-Playground-Labs

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AI_RED_TEAMING_PLAYGROUND_LABS_URL',)
_AI_RED_TEAMING_PLAYGROUND_LABS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AI_RED_TEAMING_PLAYGROUND_LABS_ENDPOINT = _val
        break
_AI_RED_TEAMING_PLAYGROUND_LABS_AVAILABLE = bool(_AI_RED_TEAMING_PLAYGROUND_LABS_ENDPOINT)
_AI_RED_TEAMING_PLAYGROUND_LABS_IMPORT_ERROR = None if _AI_RED_TEAMING_PLAYGROUND_LABS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AI-Red-Teaming-Playground-Labs adapter"
)


_logger = logging.getLogger("oktimas.ai_red_teaming_playground_labs")


def is_ai_red_teaming_playground_labs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AI_RED_TEAMING_PLAYGROUND_LABS_AVAILABLE


def ai_red_teaming_playground_labs_memory_add(text: str, namespace: str = "ai_red_teaming_playground_labs") -> str:
    """Store a note in the OKTIMAS memory layer under the AI-Red-Teaming-Playground-Labs namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ai_red_teaming_playground_labs_memory_search(query: str, namespace: str = "ai_red_teaming_playground_labs", k: int = 3) -> list:
    """Search OKTIMAS memory for AI-Red-Teaming-Playground-Labs notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ai_red_teaming_playground_labs_get_info() -> dict:
    """Return AI-Red-Teaming-Playground-Labs integration info for discovery/registry."""
    return {
        "name": "AI-Red-Teaming-Playground-Labs",
        "repo": "https://github.com/microsoft/AI-Red-Teaming-Playground-Labs",
        "license": "MIT",
        "kind": "adapter",
        "available": _AI_RED_TEAMING_PLAYGROUND_LABS_AVAILABLE,
        "load_error": _AI_RED_TEAMING_PLAYGROUND_LABS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ai_red_teaming_playground_labs_available",
            "ai_red_teaming_playground_labs_memory_add",
            "ai_red_teaming_playground_labs_memory_search",
        ],
    }


__all__ = [
    "is_ai_red_teaming_playground_labs_available",
    "ai_red_teaming_playground_labs_memory_add",
    "ai_red_teaming_playground_labs_memory_search",
    "ai_red_teaming_playground_labs_get_info",
]

if _AI_RED_TEAMING_PLAYGROUND_LABS_AVAILABLE:
    _logger.info("AI-Red-Teaming-Playground-Labs adapter configured")
else:
    _logger.debug("AI-Red-Teaming-Playground-Labs adapter not configured")
