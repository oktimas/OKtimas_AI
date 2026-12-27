"""awesome-free-llm-apis integration for OKTIMAS.

awesome-free-llm-apis (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mnfst/awesome-free-llm-apis

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AWESOME_FREE_LLM_APIS_URL',)
_AWESOME_FREE_LLM_APIS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_FREE_LLM_APIS_ENDPOINT = _val
        break
_AWESOME_FREE_LLM_APIS_AVAILABLE = bool(_AWESOME_FREE_LLM_APIS_ENDPOINT)
_AWESOME_FREE_LLM_APIS_IMPORT_ERROR = None if _AWESOME_FREE_LLM_APIS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the awesome-free-llm-apis adapter"
)


_logger = logging.getLogger("oktimas.awesome_free_llm_apis")


def is_awesome_free_llm_apis_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_FREE_LLM_APIS_AVAILABLE


def awesome_free_llm_apis_memory_add(text: str, namespace: str = "awesome_free_llm_apis") -> str:
    """Store a note in the OKTIMAS memory layer under the awesome-free-llm-apis namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_free_llm_apis_memory_search(query: str, namespace: str = "awesome_free_llm_apis", k: int = 3) -> list:
    """Search OKTIMAS memory for awesome-free-llm-apis notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_free_llm_apis_get_info() -> dict:
    """Return awesome-free-llm-apis integration info for discovery/registry."""
    return {
        "name": "awesome-free-llm-apis",
        "repo": "https://github.com/mnfst/awesome-free-llm-apis",
        "license": "unverified",
        "kind": "adapter",
        "available": _AWESOME_FREE_LLM_APIS_AVAILABLE,
        "load_error": _AWESOME_FREE_LLM_APIS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_free_llm_apis_available",
            "awesome_free_llm_apis_memory_add",
            "awesome_free_llm_apis_memory_search",
        ],
    }


__all__ = [
    "is_awesome_free_llm_apis_available",
    "awesome_free_llm_apis_memory_add",
    "awesome_free_llm_apis_memory_search",
    "awesome_free_llm_apis_get_info",
]

if _AWESOME_FREE_LLM_APIS_AVAILABLE:
    _logger.info("awesome-free-llm-apis adapter configured")
else:
    _logger.debug("awesome-free-llm-apis adapter not configured")
