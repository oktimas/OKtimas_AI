"""assistant-ui integration for OKTIMAS.

assistant-ui (unverified) [1441] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/assistant-ui/assistant-ui

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ASSISTANT_UI_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ASSISTANT_UI_2_ENDPOINT = _val
        break
_ASSISTANT_UI_2_AVAILABLE = bool(_ASSISTANT_UI_2_ENDPOINT)
_ASSISTANT_UI_2_IMPORT_ERROR = None if _ASSISTANT_UI_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the assistant-ui adapter"
)


_logger = logging.getLogger("oktimas.assistant_ui_2")


def is_assistant_ui_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ASSISTANT_UI_2_AVAILABLE


def assistant_ui_2_memory_add(text: str, namespace: str = "assistant_ui_2") -> str:
    """Store a note in the OKTIMAS memory layer under the assistant-ui namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def assistant_ui_2_memory_search(query: str, namespace: str = "assistant_ui_2", k: int = 3) -> list:
    """Search OKTIMAS memory for assistant-ui notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def assistant_ui_2_get_info() -> dict:
    """Return assistant-ui integration info for discovery/registry."""
    return {
        "name": "assistant-ui",
        "repo": "https://github.com/assistant-ui/assistant-ui",
        "license": "unverified",
        "kind": "adapter",
        "available": _ASSISTANT_UI_2_AVAILABLE,
        "load_error": _ASSISTANT_UI_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_assistant_ui_2_available",
            "assistant_ui_2_memory_add",
            "assistant_ui_2_memory_search",
        ],
    }


__all__ = [
    "is_assistant_ui_2_available",
    "assistant_ui_2_memory_add",
    "assistant_ui_2_memory_search",
    "assistant_ui_2_get_info",
]

if _ASSISTANT_UI_2_AVAILABLE:
    _logger.info("assistant-ui adapter configured")
else:
    _logger.debug("assistant-ui adapter not configured")
