"""AI Agents For Beginners integration for OKtimas.

Provides OKtimas-native access to AI Agents For Beginners.
"""
from __future__ import annotations

import os
import warnings

_AI_AGENTS_FOR_BEGINNERS_AVAILABLE = False
try:
    import ai_agents_for_beginners
    _AI_AGENTS_FOR_BEGINNERS_AVAILABLE = True
except Exception:
    _AI_AGENTS_FOR_BEGINNERS_AVAILABLE = False
    warnings.warn(
        "ai-agents-for-beginners not installed. "
        "Install with: pip install ai-agents-for-beginners"
    )

from brain import memory_layer as ml


def is_ai_agents_for_beginners_available() -> bool:
    """Check if ai-agents-for-beginners is available."""
    return _AI_AGENTS_FOR_BEGINNERS_AVAILABLE


def ai_agents_for_beginners_get_info() -> dict:
    """Return AI Agents For Beginners integration info."""
    return {
        "name": "AI Agents For Beginners",
        "repo": "https://github.com/microsoft/ai-agents-for-beginners",
        "license": "MIT",
        "available": _AI_AGENTS_FOR_BEGINNERS_AVAILABLE,
        "capabilities": [
            "is_ai_agents_for_beginners_available",
            "ai_agents_for_beginners_memory_add",
            "ai_agents_for_beginners_memory_search",
            "ai_agents_for_beginners_record_output",
        ],
    }


def get_ai_agents_for_beginners_status() -> str:
    """Get status of ai-agents-for-beginners integration."""
    if _AI_AGENTS_FOR_BEGINNERS_AVAILABLE:
        return "🟡 AI Agents For Beginners available"
    return "⚪ AI Agents For Beginners not installed"


def ai_agents_for_beginners_memory_add(text: str, namespace: str = "ai_agents_for_beginners") -> str:
    """Add memory using AI Agents For Beginners format."""
    full_text = f"[ai_agents_for_beginners] {text}"
    return ml.mem_add(full_text, ns=namespace)


def ai_agents_for_beginners_memory_search(query: str, namespace: str = "ai_agents_for_beginners", k: int = 3) -> list:
    """Search memory using AI Agents For Beginners query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def ai_agents_for_beginners_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[ai_agents_for_beginners] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
