"""web3gpt integration for OKTIMAS.

web3gpt (MIT) [49] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/markeljan/web3gpt

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WEB3GPT_URL',)
_WEB3GPT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WEB3GPT_ENDPOINT = _val
        break
_WEB3GPT_AVAILABLE = bool(_WEB3GPT_ENDPOINT)
_WEB3GPT_IMPORT_ERROR = None if _WEB3GPT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the web3gpt adapter"
)


_logger = logging.getLogger("oktimas.web3gpt")


def is_web3gpt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WEB3GPT_AVAILABLE


def web3gpt_memory_add(text: str, namespace: str = "web3gpt") -> str:
    """Store a note in the OKTIMAS memory layer under the web3gpt namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def web3gpt_memory_search(query: str, namespace: str = "web3gpt", k: int = 3) -> list:
    """Search OKTIMAS memory for web3gpt notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def web3gpt_get_info() -> dict:
    """Return web3gpt integration info for discovery/registry."""
    return {
        "name": "web3gpt",
        "repo": "https://github.com/markeljan/web3gpt",
        "license": "MIT",
        "kind": "adapter",
        "available": _WEB3GPT_AVAILABLE,
        "load_error": _WEB3GPT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_web3gpt_available",
            "web3gpt_memory_add",
            "web3gpt_memory_search",
        ],
    }


__all__ = [
    "is_web3gpt_available",
    "web3gpt_memory_add",
    "web3gpt_memory_search",
    "web3gpt_get_info",
]

if _WEB3GPT_AVAILABLE:
    _logger.info("web3gpt adapter configured")
else:
    _logger.debug("web3gpt adapter not configured")
