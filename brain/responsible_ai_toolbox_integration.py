"""microsoft/responsible-ai-toolbox integration for OKTIMAS.

microsoft/responsible-ai-toolbox (MIT) [1659] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/responsible-ai-toolbox

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RESPONSIBLE_AI_TOOLBOX_URL',)
_RESPONSIBLE_AI_TOOLBOX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RESPONSIBLE_AI_TOOLBOX_ENDPOINT = _val
        break
_RESPONSIBLE_AI_TOOLBOX_AVAILABLE = bool(_RESPONSIBLE_AI_TOOLBOX_ENDPOINT)
_RESPONSIBLE_AI_TOOLBOX_IMPORT_ERROR = None if _RESPONSIBLE_AI_TOOLBOX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the microsoft/responsible-ai-toolbox adapter"
)


_logger = logging.getLogger("oktimas.responsible_ai_toolbox")


def is_responsible_ai_toolbox_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RESPONSIBLE_AI_TOOLBOX_AVAILABLE


def responsible_ai_toolbox_memory_add(text: str, namespace: str = "responsible_ai_toolbox") -> str:
    """Store a note in the OKTIMAS memory layer under the microsoft/responsible-ai-toolbox namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def responsible_ai_toolbox_memory_search(query: str, namespace: str = "responsible_ai_toolbox", k: int = 3) -> list:
    """Search OKTIMAS memory for microsoft/responsible-ai-toolbox notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def responsible_ai_toolbox_get_info() -> dict:
    """Return microsoft/responsible-ai-toolbox integration info for discovery/registry."""
    return {
        "name": "microsoft/responsible-ai-toolbox",
        "repo": "https://github.com/microsoft/responsible-ai-toolbox",
        "license": "MIT",
        "kind": "adapter",
        "available": _RESPONSIBLE_AI_TOOLBOX_AVAILABLE,
        "load_error": _RESPONSIBLE_AI_TOOLBOX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_responsible_ai_toolbox_available",
            "responsible_ai_toolbox_memory_add",
            "responsible_ai_toolbox_memory_search",
        ],
    }


__all__ = [
    "is_responsible_ai_toolbox_available",
    "responsible_ai_toolbox_memory_add",
    "responsible_ai_toolbox_memory_search",
    "responsible_ai_toolbox_get_info",
]

if _RESPONSIBLE_AI_TOOLBOX_AVAILABLE:
    _logger.info("microsoft/responsible-ai-toolbox adapter configured")
else:
    _logger.debug("microsoft/responsible-ai-toolbox adapter not configured")
