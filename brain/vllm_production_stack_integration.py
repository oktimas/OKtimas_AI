"""vLLM Production Stack integration for OKTIMAS.

vLLM Production Stack (unverified) [351] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vllm-project/production-stack

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VLLM_PRODUCTION_STACK_URL',)
_VLLM_PRODUCTION_STACK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VLLM_PRODUCTION_STACK_ENDPOINT = _val
        break
_VLLM_PRODUCTION_STACK_AVAILABLE = bool(_VLLM_PRODUCTION_STACK_ENDPOINT)
_VLLM_PRODUCTION_STACK_IMPORT_ERROR = None if _VLLM_PRODUCTION_STACK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the vLLM Production Stack adapter"
)


_logger = logging.getLogger("oktimas.vllm_production_stack")


def is_vllm_production_stack_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VLLM_PRODUCTION_STACK_AVAILABLE


def vllm_production_stack_memory_add(text: str, namespace: str = "vllm_production_stack") -> str:
    """Store a note in the OKTIMAS memory layer under the vLLM Production Stack namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vllm_production_stack_memory_search(query: str, namespace: str = "vllm_production_stack", k: int = 3) -> list:
    """Search OKTIMAS memory for vLLM Production Stack notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vllm_production_stack_get_info() -> dict:
    """Return vLLM Production Stack integration info for discovery/registry."""
    return {
        "name": "vLLM Production Stack",
        "repo": "https://github.com/vllm-project/production-stack",
        "license": "unverified",
        "kind": "adapter",
        "available": _VLLM_PRODUCTION_STACK_AVAILABLE,
        "load_error": _VLLM_PRODUCTION_STACK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vllm_production_stack_available",
            "vllm_production_stack_memory_add",
            "vllm_production_stack_memory_search",
        ],
    }


__all__ = [
    "is_vllm_production_stack_available",
    "vllm_production_stack_memory_add",
    "vllm_production_stack_memory_search",
    "vllm_production_stack_get_info",
]

if _VLLM_PRODUCTION_STACK_AVAILABLE:
    _logger.info("vLLM Production Stack adapter configured")
else:
    _logger.debug("vLLM Production Stack adapter not configured")
