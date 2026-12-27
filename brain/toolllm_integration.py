"""ToolLLM integration for OKTIMAS.

ToolLLM (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kshitij007-docker/toolllm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TOOLLLM_URL',)
_TOOLLLM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TOOLLLM_ENDPOINT = _val
        break
_TOOLLLM_AVAILABLE = bool(_TOOLLLM_ENDPOINT)
_TOOLLLM_IMPORT_ERROR = None if _TOOLLLM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ToolLLM adapter"
)


_logger = logging.getLogger("oktimas.toolllm")


def is_toolllm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TOOLLLM_AVAILABLE


def toolllm_memory_add(text: str, namespace: str = "toolllm") -> str:
    """Store a note in the OKTIMAS memory layer under the ToolLLM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def toolllm_memory_search(query: str, namespace: str = "toolllm", k: int = 3) -> list:
    """Search OKTIMAS memory for ToolLLM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def toolllm_get_info() -> dict:
    """Return ToolLLM integration info for discovery/registry."""
    return {
        "name": "ToolLLM",
        "repo": "https://github.com/kshitij007-docker/toolllm",
        "license": "unverified",
        "kind": "adapter",
        "available": _TOOLLLM_AVAILABLE,
        "load_error": _TOOLLLM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_toolllm_available",
            "toolllm_memory_add",
            "toolllm_memory_search",
        ],
    }


__all__ = [
    "is_toolllm_available",
    "toolllm_memory_add",
    "toolllm_memory_search",
    "toolllm_get_info",
]

if _TOOLLLM_AVAILABLE:
    _logger.info("ToolLLM adapter configured")
else:
    _logger.debug("ToolLLM adapter not configured")
