"""GenerativeAIExamples integration for OKTIMAS.

GenerativeAIExamples (unverified) [322] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NVIDIA/GenerativeAIExamples

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GENERATIVEAIEXAMPLES_URL',)
_GENERATIVEAIEXAMPLES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GENERATIVEAIEXAMPLES_ENDPOINT = _val
        break
_GENERATIVEAIEXAMPLES_AVAILABLE = bool(_GENERATIVEAIEXAMPLES_ENDPOINT)
_GENERATIVEAIEXAMPLES_IMPORT_ERROR = None if _GENERATIVEAIEXAMPLES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GenerativeAIExamples adapter"
)


_logger = logging.getLogger("oktimas.generativeaiexamples")


def is_generativeaiexamples_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GENERATIVEAIEXAMPLES_AVAILABLE


def generativeaiexamples_memory_add(text: str, namespace: str = "generativeaiexamples") -> str:
    """Store a note in the OKTIMAS memory layer under the GenerativeAIExamples namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def generativeaiexamples_memory_search(query: str, namespace: str = "generativeaiexamples", k: int = 3) -> list:
    """Search OKTIMAS memory for GenerativeAIExamples notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def generativeaiexamples_get_info() -> dict:
    """Return GenerativeAIExamples integration info for discovery/registry."""
    return {
        "name": "GenerativeAIExamples",
        "repo": "https://github.com/NVIDIA/GenerativeAIExamples",
        "license": "unverified",
        "kind": "adapter",
        "available": _GENERATIVEAIEXAMPLES_AVAILABLE,
        "load_error": _GENERATIVEAIEXAMPLES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_generativeaiexamples_available",
            "generativeaiexamples_memory_add",
            "generativeaiexamples_memory_search",
        ],
    }


__all__ = [
    "is_generativeaiexamples_available",
    "generativeaiexamples_memory_add",
    "generativeaiexamples_memory_search",
    "generativeaiexamples_get_info",
]

if _GENERATIVEAIEXAMPLES_AVAILABLE:
    _logger.info("GenerativeAIExamples adapter configured")
else:
    _logger.debug("GenerativeAIExamples adapter not configured")
