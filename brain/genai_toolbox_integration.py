"""GenAI Toolbox integration for OKTIMAS.

GenAI Toolbox (unverified) [616] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/googleapis/mcp-toolbox

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GENAI_TOOLBOX_URL',)
_GENAI_TOOLBOX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GENAI_TOOLBOX_ENDPOINT = _val
        break
_GENAI_TOOLBOX_AVAILABLE = bool(_GENAI_TOOLBOX_ENDPOINT)
_GENAI_TOOLBOX_IMPORT_ERROR = None if _GENAI_TOOLBOX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GenAI Toolbox adapter"
)


_logger = logging.getLogger("oktimas.genai_toolbox")


def is_genai_toolbox_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GENAI_TOOLBOX_AVAILABLE


def genai_toolbox_memory_add(text: str, namespace: str = "genai_toolbox") -> str:
    """Store a note in the OKTIMAS memory layer under the GenAI Toolbox namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def genai_toolbox_memory_search(query: str, namespace: str = "genai_toolbox", k: int = 3) -> list:
    """Search OKTIMAS memory for GenAI Toolbox notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def genai_toolbox_get_info() -> dict:
    """Return GenAI Toolbox integration info for discovery/registry."""
    return {
        "name": "GenAI Toolbox",
        "repo": "https://github.com/googleapis/mcp-toolbox",
        "license": "unverified",
        "kind": "adapter",
        "available": _GENAI_TOOLBOX_AVAILABLE,
        "load_error": _GENAI_TOOLBOX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_genai_toolbox_available",
            "genai_toolbox_memory_add",
            "genai_toolbox_memory_search",
        ],
    }


__all__ = [
    "is_genai_toolbox_available",
    "genai_toolbox_memory_add",
    "genai_toolbox_memory_search",
    "genai_toolbox_get_info",
]

if _GENAI_TOOLBOX_AVAILABLE:
    _logger.info("GenAI Toolbox adapter configured")
else:
    _logger.debug("GenAI Toolbox adapter not configured")
