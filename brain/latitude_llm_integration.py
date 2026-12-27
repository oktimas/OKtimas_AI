"""latitude-llm integration for OKTIMAS.

latitude-llm (MIT) [83] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/latitude-dev/latitude-llm

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LATITUDE_LLM_URL',)
_LATITUDE_LLM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LATITUDE_LLM_ENDPOINT = _val
        break
_LATITUDE_LLM_AVAILABLE = bool(_LATITUDE_LLM_ENDPOINT)
_LATITUDE_LLM_IMPORT_ERROR = None if _LATITUDE_LLM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the latitude-llm adapter"
)


_logger = logging.getLogger("oktimas.latitude_llm")


def is_latitude_llm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LATITUDE_LLM_AVAILABLE


def latitude_llm_memory_add(text: str, namespace: str = "latitude_llm") -> str:
    """Store a note in the OKTIMAS memory layer under the latitude-llm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def latitude_llm_memory_search(query: str, namespace: str = "latitude_llm", k: int = 3) -> list:
    """Search OKTIMAS memory for latitude-llm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def latitude_llm_get_info() -> dict:
    """Return latitude-llm integration info for discovery/registry."""
    return {
        "name": "latitude-llm",
        "repo": "https://github.com/latitude-dev/latitude-llm",
        "license": "MIT",
        "kind": "adapter",
        "available": _LATITUDE_LLM_AVAILABLE,
        "load_error": _LATITUDE_LLM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_latitude_llm_available",
            "latitude_llm_memory_add",
            "latitude_llm_memory_search",
        ],
    }


__all__ = [
    "is_latitude_llm_available",
    "latitude_llm_memory_add",
    "latitude_llm_memory_search",
    "latitude_llm_get_info",
]

if _LATITUDE_LLM_AVAILABLE:
    _logger.info("latitude-llm adapter configured")
else:
    _logger.debug("latitude-llm adapter not configured")
