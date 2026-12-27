"""awesome-llm-security integration for OKTIMAS.

awesome-llm-security (unverified) [1496] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/corca-ai/awesome-llm-security

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_AWESOME_LLM_SECURITY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_LLM_SECURITY_ENDPOINT = _val
        break
_AWESOME_LLM_SECURITY_AVAILABLE = bool(_AWESOME_LLM_SECURITY_ENDPOINT)
_AWESOME_LLM_SECURITY_IMPORT_ERROR = None if _AWESOME_LLM_SECURITY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the awesome-llm-security adapter"
)


_logger = logging.getLogger("oktimas.awesome_llm_security")


def is_awesome_llm_security_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_LLM_SECURITY_AVAILABLE


def awesome_llm_security_memory_add(text: str, namespace: str = "awesome_llm_security") -> str:
    """Store a note in the OKTIMAS memory layer under the awesome-llm-security namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_llm_security_memory_search(query: str, namespace: str = "awesome_llm_security", k: int = 3) -> list:
    """Search OKTIMAS memory for awesome-llm-security notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_llm_security_get_info() -> dict:
    """Return awesome-llm-security integration info for discovery/registry."""
    return {
        "name": "awesome-llm-security",
        "repo": "https://github.com/corca-ai/awesome-llm-security",
        "license": "unverified",
        "kind": "adapter",
        "available": _AWESOME_LLM_SECURITY_AVAILABLE,
        "load_error": _AWESOME_LLM_SECURITY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_llm_security_available",
            "awesome_llm_security_memory_add",
            "awesome_llm_security_memory_search",
        ],
    }


__all__ = [
    "is_awesome_llm_security_available",
    "awesome_llm_security_memory_add",
    "awesome_llm_security_memory_search",
    "awesome_llm_security_get_info",
]

if _AWESOME_LLM_SECURITY_AVAILABLE:
    _logger.info("awesome-llm-security adapter configured")
else:
    _logger.debug("awesome-llm-security adapter not configured")
