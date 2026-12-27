"""text-generation-webui integration for OKTIMAS.

text-generation-webui (unverified) [316] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/oobabooga/textgen

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TEXT_GENERATION_WEBUI_URL',)
_TEXT_GENERATION_WEBUI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TEXT_GENERATION_WEBUI_ENDPOINT = _val
        break
_TEXT_GENERATION_WEBUI_AVAILABLE = bool(_TEXT_GENERATION_WEBUI_ENDPOINT)
_TEXT_GENERATION_WEBUI_IMPORT_ERROR = None if _TEXT_GENERATION_WEBUI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the text-generation-webui adapter"
)


_logger = logging.getLogger("oktimas.text_generation_webui")


def is_text_generation_webui_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TEXT_GENERATION_WEBUI_AVAILABLE


def text_generation_webui_memory_add(text: str, namespace: str = "text_generation_webui") -> str:
    """Store a note in the OKTIMAS memory layer under the text-generation-webui namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def text_generation_webui_memory_search(query: str, namespace: str = "text_generation_webui", k: int = 3) -> list:
    """Search OKTIMAS memory for text-generation-webui notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def text_generation_webui_get_info() -> dict:
    """Return text-generation-webui integration info for discovery/registry."""
    return {
        "name": "text-generation-webui",
        "repo": "https://github.com/oobabooga/textgen",
        "license": "unverified",
        "kind": "adapter",
        "available": _TEXT_GENERATION_WEBUI_AVAILABLE,
        "load_error": _TEXT_GENERATION_WEBUI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_text_generation_webui_available",
            "text_generation_webui_memory_add",
            "text_generation_webui_memory_search",
        ],
    }


__all__ = [
    "is_text_generation_webui_available",
    "text_generation_webui_memory_add",
    "text_generation_webui_memory_search",
    "text_generation_webui_get_info",
]

if _TEXT_GENERATION_WEBUI_AVAILABLE:
    _logger.info("text-generation-webui adapter configured")
else:
    _logger.debug("text-generation-webui adapter not configured")
