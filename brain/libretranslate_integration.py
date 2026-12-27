"""LibreTranslate integration for OKtimas — Translation.

Provides OKtimas-native access to LibreTranslate's translation.
"""
from __future__ import annotations

import os
import warnings

_LIBRETRANSLATE_AVAILABLE = False
try:
    import libretranslate
    _LIBRETRANSLATE_AVAILABLE = True
except Exception:
    _LIBRETRANSLATE_AVAILABLE = False
    warnings.warn(
        "libretranslate not installed. "
        "Install with: pip install libretranslate-py"
    )

from brain import memory_layer as ml


def is_libretranslate_available() -> bool:
    """Check if libretranslate is available."""
    return _LIBRETRANSLATE_AVAILABLE


def get_libretranslate_status() -> str:
    """Get status of libretranslate integration."""
    if _LIBRETRANSLATE_AVAILABLE:
        return "🟡 LibreTranslate available"
    return "⚪ LibreTranslate not installed"


def libretranslate_memory_add(text: str, namespace: str = "libretranslate") -> str:
    """Add memory using LibreTranslate format."""
    full_text = f"[libretranslate] {text}"
    return ml.mem_add(full_text, ns=namespace)


def libretranslate_memory_search(query: str, namespace: str = "libretranslate", k: int = 3) -> list:
    """Search memory using LibreTranslate query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def libretranslate_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[libretranslate] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
