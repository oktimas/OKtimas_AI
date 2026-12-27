"""Open-LLM-VTuber integration for OKTIMAS.

Open-LLM-VTuber (unverified) [216] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Open-LLM-VTuber/Open-LLM-VTuber

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPEN_LLM_VTUBER_URL',)
_OPEN_LLM_VTUBER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_LLM_VTUBER_ENDPOINT = _val
        break
_OPEN_LLM_VTUBER_AVAILABLE = bool(_OPEN_LLM_VTUBER_ENDPOINT)
_OPEN_LLM_VTUBER_IMPORT_ERROR = None if _OPEN_LLM_VTUBER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Open-LLM-VTuber adapter"
)


_logger = logging.getLogger("oktimas.open_llm_vtuber")


def is_open_llm_vtuber_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_LLM_VTUBER_AVAILABLE


def open_llm_vtuber_memory_add(text: str, namespace: str = "open_llm_vtuber") -> str:
    """Store a note in the OKTIMAS memory layer under the Open-LLM-VTuber namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_llm_vtuber_memory_search(query: str, namespace: str = "open_llm_vtuber", k: int = 3) -> list:
    """Search OKTIMAS memory for Open-LLM-VTuber notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_llm_vtuber_get_info() -> dict:
    """Return Open-LLM-VTuber integration info for discovery/registry."""
    return {
        "name": "Open-LLM-VTuber",
        "repo": "https://github.com/Open-LLM-VTuber/Open-LLM-VTuber",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPEN_LLM_VTUBER_AVAILABLE,
        "load_error": _OPEN_LLM_VTUBER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_llm_vtuber_available",
            "open_llm_vtuber_memory_add",
            "open_llm_vtuber_memory_search",
        ],
    }


__all__ = [
    "is_open_llm_vtuber_available",
    "open_llm_vtuber_memory_add",
    "open_llm_vtuber_memory_search",
    "open_llm_vtuber_get_info",
]

if _OPEN_LLM_VTUBER_AVAILABLE:
    _logger.info("Open-LLM-VTuber adapter configured")
else:
    _logger.debug("Open-LLM-VTuber adapter not configured")
