"""
vLLM integration for OKTIMAS.

Provides select vLLM capabilities integrated into the OKTIMAS framework.
vLLM is a high-throughput and memory-efficient inference and serving engine
for LLMs with PagedAttention.

License: Apache 2.0 (compatible with OKTIMAS - permissive license)
Original: https://github.com/vllm-project/vllm
"""

from __future__ import annotations

import logging

# vLLM integration - only load if available
_VLLM_AVAILABLE = False

try:
    import vllm  # vllm
    _VLLM_AVAILABLE = True
except Exception:
    vllm = None

_logger = logging.getLogger("oktimas.vllm")


def is_vllm_available() -> bool:
    """Check if vLLM is available in the current environment."""
    return _VLLM_AVAILABLE


def vllm_get_info() -> dict:
    """Return vLLM integration info for discovery/registry."""
    return {
        "name": "vLLM",
        "repo": "https://github.com/vllm-project/vllm",
        "license": "Apache-2.0",
        "available": _VLLM_AVAILABLE,
        "capabilities": [
            "is_vllm_available",
            "vllm_memory_add",
            "vllm_memory_search",
        ],
    }


def vllm_memory_add(text: str, namespace: str = "vllm") -> str:
    """Add memory using vLLM format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vllm_memory_search(query: str, namespace: str = "vllm", k: int = 3) -> list:
    """Search memory using vLLM query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


# Export key symbols for easy importing
__all__ = [
    "is_vllm_available",
    "vllm_get_info",
    "vllm_memory_add",
    "vllm_memory_search",
]

# Log integration status
if _VLLM_AVAILABLE:
    _logger.info("vLLM integration loaded successfully")
else:
    _logger.debug("vLLM not available - integration will be no-op")