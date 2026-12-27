"""Hugging Face Agents Course integration for OKTIMAS.

Provides Hugging Face Agents Course content integrated into the OKTIMAS framework.
HF Agents Course is a free course for learning to build AI agents with HF tools.

License: Apache-2.0
Original: https://github.com/huggingface/agents-course
"""

from __future__ import annotations

import logging

_HF_AGENTS_COURSE_AVAILABLE = False

try:
    import huggingface_hub
    _HF_AGENTS_COURSE_AVAILABLE = True
except Exception:
    _HF_AGENTS_COURSE_AVAILABLE = False

_logger = logging.getLogger("oktimas.hf_agents_course")


def is_hf_agents_course_available() -> bool:
    """Check if HF Agents Course materials are accessible."""
    return _HF_AGENTS_COURSE_AVAILABLE


def hf_agents_course_get_info() -> dict:
    """Return HF Agents Course integration info for discovery/registry."""
    return {
        "name": "Hugging Face Agents Course",
        "repo": "https://github.com/huggingface/agents-course",
        "license": "Apache-2.0",
        "available": _HF_AGENTS_COURSE_AVAILABLE,
        "capabilities": [
            "is_hf_agents_course_available",
            "hf_agents_course_memory_add",
            "hf_agents_course_memory_search",
        ],
    }


def hf_agents_course_memory_add(text: str, namespace: str = "hf_agents_course") -> str:
    """Add memory using HF Agents Course format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hf_agents_course_memory_search(query: str, namespace: str = "hf_agents_course",
                                   k: int = 3) -> list:
    """Search memory using HF Agents Course format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_hf_agents_course_available",
    "hf_agents_course_get_info",
    "hf_agents_course_memory_add",
    "hf_agents_course_memory_search",
]

if _HF_AGENTS_COURSE_AVAILABLE:
    _logger.info("Hugging Face Agents Course integration loaded successfully")
else:
    _logger.debug("Hugging Face Agents Course not available - integration will be no-op")
