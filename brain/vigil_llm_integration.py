"""vigil-llm integration for OKTIMAS.

vigil-llm (unverified) [1466] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/deadbits/vigil-llm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_VIGIL_LLM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VIGIL_LLM_ENDPOINT = _val
        break
_VIGIL_LLM_AVAILABLE = bool(_VIGIL_LLM_ENDPOINT)
_VIGIL_LLM_IMPORT_ERROR = None if _VIGIL_LLM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the vigil-llm adapter"
)


_logger = logging.getLogger("oktimas.vigil_llm")


def is_vigil_llm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VIGIL_LLM_AVAILABLE


def vigil_llm_memory_add(text: str, namespace: str = "vigil_llm") -> str:
    """Store a note in the OKTIMAS memory layer under the vigil-llm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vigil_llm_memory_search(query: str, namespace: str = "vigil_llm", k: int = 3) -> list:
    """Search OKTIMAS memory for vigil-llm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vigil_llm_get_info() -> dict:
    """Return vigil-llm integration info for discovery/registry."""
    return {
        "name": "vigil-llm",
        "repo": "https://github.com/deadbits/vigil-llm",
        "license": "unverified",
        "kind": "adapter",
        "available": _VIGIL_LLM_AVAILABLE,
        "load_error": _VIGIL_LLM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vigil_llm_available",
            "vigil_llm_memory_add",
            "vigil_llm_memory_search",
        ],
    }


__all__ = [
    "is_vigil_llm_available",
    "vigil_llm_memory_add",
    "vigil_llm_memory_search",
    "vigil_llm_get_info",
]

if _VIGIL_LLM_AVAILABLE:
    _logger.info("vigil-llm adapter configured")
else:
    _logger.debug("vigil-llm adapter not configured")
