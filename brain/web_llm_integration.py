"""web-llm integration for OKTIMAS.

web-llm (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mlc-ai/web-llm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WEB_LLM_URL',)
_WEB_LLM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WEB_LLM_ENDPOINT = _val
        break
_WEB_LLM_AVAILABLE = bool(_WEB_LLM_ENDPOINT)
_WEB_LLM_IMPORT_ERROR = None if _WEB_LLM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the web-llm adapter"
)


_logger = logging.getLogger("oktimas.web_llm")


def is_web_llm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WEB_LLM_AVAILABLE


def web_llm_memory_add(text: str, namespace: str = "web_llm") -> str:
    """Store a note in the OKTIMAS memory layer under the web-llm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def web_llm_memory_search(query: str, namespace: str = "web_llm", k: int = 3) -> list:
    """Search OKTIMAS memory for web-llm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def web_llm_get_info() -> dict:
    """Return web-llm integration info for discovery/registry."""
    return {
        "name": "web-llm",
        "repo": "https://github.com/mlc-ai/web-llm",
        "license": "unverified",
        "kind": "adapter",
        "available": _WEB_LLM_AVAILABLE,
        "load_error": _WEB_LLM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_web_llm_available",
            "web_llm_memory_add",
            "web_llm_memory_search",
        ],
    }


__all__ = [
    "is_web_llm_available",
    "web_llm_memory_add",
    "web_llm_memory_search",
    "web_llm_get_info",
]

if _WEB_LLM_AVAILABLE:
    _logger.info("web-llm adapter configured")
else:
    _logger.debug("web-llm adapter not configured")
