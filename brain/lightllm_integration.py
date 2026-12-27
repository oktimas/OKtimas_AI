"""LightLLM integration for OKTIMAS.

LightLLM (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/modeltc/lightllm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIGHTLLM_URL',)
_LIGHTLLM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIGHTLLM_ENDPOINT = _val
        break
_LIGHTLLM_AVAILABLE = bool(_LIGHTLLM_ENDPOINT)
_LIGHTLLM_IMPORT_ERROR = None if _LIGHTLLM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LightLLM adapter"
)


_logger = logging.getLogger("oktimas.lightllm")


def is_lightllm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIGHTLLM_AVAILABLE


def lightllm_memory_add(text: str, namespace: str = "lightllm") -> str:
    """Store a note in the OKTIMAS memory layer under the LightLLM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lightllm_memory_search(query: str, namespace: str = "lightllm", k: int = 3) -> list:
    """Search OKTIMAS memory for LightLLM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lightllm_get_info() -> dict:
    """Return LightLLM integration info for discovery/registry."""
    return {
        "name": "LightLLM",
        "repo": "https://github.com/modeltc/lightllm",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIGHTLLM_AVAILABLE,
        "load_error": _LIGHTLLM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lightllm_available",
            "lightllm_memory_add",
            "lightllm_memory_search",
        ],
    }


__all__ = [
    "is_lightllm_available",
    "lightllm_memory_add",
    "lightllm_memory_search",
    "lightllm_get_info",
]

if _LIGHTLLM_AVAILABLE:
    _logger.info("LightLLM adapter configured")
else:
    _logger.debug("LightLLM adapter not configured")
