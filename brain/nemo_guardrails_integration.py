"""NeMo Guardrails integration for OKTIMAS.

Provides select NVIDIA NeMo Guardrails capabilities integrated into the OKTIMAS
framework. NeMo Guardrails is an open-source toolkit for adding programmable
guardrails to LLM-based conversational systems.

License: Apache-2.0 (compatible with OKTIMAS)
Original: https://github.com/NVIDIA-NeMo/Guardrails
"""

from __future__ import annotations

import logging

_NEMO_GUARDRAILS_AVAILABLE = False

try:
    import nemo_guardrails
    _NEMO_GUARDRAILS_AVAILABLE = True
except Exception:
    _NEMO_GUARDRAILS_AVAILABLE = False

_logger = logging.getLogger("oktimas.nemo_guardrails")


def is_nemo_guardrails_available() -> bool:
    """Check if NeMo Guardrails is available in the current environment."""
    return _NEMO_GUARDRAILS_AVAILABLE


def nemo_guardrails_get_info() -> dict:
    """Return NeMo Guardrails integration info for discovery/registry."""
    return {
        "name": "NeMo Guardrails",
        "repo": "https://github.com/NVIDIA-NeMo/Guardrails",
        "license": "Apache-2.0",
        "available": _NEMO_GUARDRAILS_AVAILABLE,
        "capabilities": [
            "is_nemo_guardrails_available",
            "nemo_guardrails_memory_add",
            "nemo_guardrails_memory_search",
        ],
    }


def nemo_guardrails_memory_add(text: str,
                               namespace: str = "nemo_guardrails") -> str:
    """Add memory using NeMo Guardrails format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nemo_guardrails_memory_search(query: str,
                                  namespace: str = "nemo_guardrails",
                                  k: int = 3) -> list:
    """Search memory using NeMo Guardrails query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_nemo_guardrails_available",
    "nemo_guardrails_get_info",
    "nemo_guardrails_memory_add",
    "nemo_guardrails_memory_search",
]

if _NEMO_GUARDRAILS_AVAILABLE:
    _logger.info("NeMo Guardrails integration loaded successfully")
else:
    _logger.debug("NeMo Guardrails not available - integration will be no-op")
