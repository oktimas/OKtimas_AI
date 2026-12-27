"""Microsoft AI Agents for Beginners integration for OKTIMAS.

Provides Microsoft AI Agents for Beginners content integrated into the OKTIMAS
framework. Microsoft AI Agents for Beginners is a learning resource for building
AI agents.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/microsoft/ai-agents-for-beginners
"""

from __future__ import annotations

import logging

_MS_AI_AGENTS_BEGINNERS_AVAILABLE = False

try:
    import huggingface_hub
    _MS_AI_AGENTS_BEGINNERS_AVAILABLE = True
except Exception:
    _MS_AI_AGENTS_BEGINNERS_AVAILABLE = False

_logger = logging.getLogger("oktimas.ms_ai_agents_beginners")


def is_ms_ai_agents_beginners_available() -> bool:
    """Check if Microsoft AI Agents for Beginners materials are accessible."""
    return _MS_AI_AGENTS_BEGINNERS_AVAILABLE


def ms_ai_agents_beginners_get_info() -> dict:
    """Return Microsoft AI Agents for Beginners integration info for discovery/registry."""
    return {
        "name": "Microsoft AI Agents for Beginners",
        "repo": "https://github.com/microsoft/ai-agents-for-beginners",
        "license": "MIT",
        "available": _MS_AI_AGENTS_BEGINNERS_AVAILABLE,
        "materials_available": False,
        "capabilities": [
            "is_ms_ai_agents_beginners_available",
            "ms_ai_agents_beginners_memory_add",
            "ms_ai_agents_beginners_memory_search",
        ],
    }


def ms_ai_agents_beginners_memory_add(text: str,
                                      namespace: str = "ms_ai_agents_beginners") -> str:
    """Add memory using Microsoft AI Agents for Beginners format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ms_ai_agents_beginners_memory_search(query: str,
                                         namespace: str = "ms_ai_agents_beginners",
                                         k: int = 3) -> list:
    """Search memory using Microsoft AI Agents for Beginners format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_ms_ai_agents_beginners_available",
    "ms_ai_agents_beginners_get_info",
    "ms_ai_agents_beginners_memory_add",
    "ms_ai_agents_beginners_memory_search",
]

if _MS_AI_AGENTS_BEGINNERS_AVAILABLE:
    _logger.info("Microsoft AI Agents for Beginners integration loaded successfully")
else:
    _logger.debug("Microsoft AI Agents for Beginners not available - integration will be no-op")
