"""Pandas integration for OKtimas — Data Analysis.

Provides OKtimas-native access to Pandas's data manipulation library.
"""
from __future__ import annotations

import os
import warnings

from brain.lazy_optional import OptionalModule

# pandas costs ~1.3s at import, so it is probed on first use, not at agent boot.
_PANDAS = OptionalModule("pandas")

from brain import memory_layer as ml


def is_pandas_available() -> bool:
    """Check if pandas is available (probes once, then caches)."""
    return _PANDAS.available()


def get_pandas_status() -> str:
    """Get status of pandas integration."""
    if _PANDAS.available():
        return "🟡 Pandas available"
    return "⚪ Pandas not installed"


def pandas_memory_add(text: str, namespace: str = "pandas") -> str:
    """Add memory using Pandas format."""
    full_text = f"[pandas] {text}"
    return ml.mem_add(full_text, ns=namespace)


def pandas_memory_search(query: str, namespace: str = "pandas", k: int = 3) -> list:
    """Search memory using Pandas query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def pandas_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[pandas] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
