"""Prompt Engineering Guide integration for OKtimas.

Provides OKtimas-native access to Prompt Engineering Guide.
"""
from __future__ import annotations

import os
import warnings

_PROMPT_ENGINEERING_GUIDE_AVAILABLE = False
try:
    import prompt_engineering_guide
    _PROMPT_ENGINEERING_GUIDE_AVAILABLE = True
except Exception:
    _PROMPT_ENGINEERING_GUIDE_AVAILABLE = False
    warnings.warn(
        "prompt engineering guide not installed. "
        "Install with: pip install prompt-engineering-guide"
    )

from brain import memory_layer as ml


def is_prompt_engineering_guide_available() -> bool:
    """Check if prompt engineering guide is available."""
    return _PROMPT_ENGINEERING_GUIDE_AVAILABLE


def get_prompt_engineering_guide_status() -> str:
    """Get status of prompt engineering guide integration."""
    if _PROMPT_ENGINEERING_GUIDE_AVAILABLE:
        return "🟡 Prompt Engineering Guide available"
    return "⚪ Prompt Engineering Guide not installed"


def prompt_engineering_guide_memory_add(text: str, namespace: str = "prompt_engineering_guide") -> str:
    """Add memory using Prompt Engineering Guide format."""
    full_text = f"[prompt_engineering_guide] {text}"
    return ml.mem_add(full_text, ns=namespace)


def prompt_engineering_guide_memory_search(query: str, namespace: str = "prompt_engineering_guide", k: int = 3) -> list:
    """Search memory using Prompt Engineering Guide query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def prompt_engineering_guide_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[prompt_engineering_guide] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
