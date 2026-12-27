# File: brain/hindsight_integration.py
"""Hindsight agent-memory upgrade (Wave-5 repo #42, Apache-2.0).

hindsight-client 1.2.1 installed. Hindsight's retain/recall/reflect API
maps onto OKTIMAS memory_layer as a LEARN layer: experiences stored now
become better answers later. Local-first: bank URL configurable via env
(HINDSIGHT_BANK_URL); without a running bank, wrappers degrade gracefully
(never crash the agent).

Integration style: MODULE (brain layer), registry: hindsight_tool.
"""
from __future__ import annotations

import json
import os

from brain import memory_layer as ml


def _client():
    """HindsightClient if configured + importable, else None (graceful)."""
    try:
        from hindsight_client import HindsightClient  # type: ignore
    except Exception:
        return None
    url = os.getenv("HINDSIGHT_BANK_URL", "http://localhost:8901")
    try:
        return HindsightClient(bank_url=url)
    except Exception:  # noqa: BLE001
        return None


def is_available() -> bool:
    return _client() is not None


def hs_retain(text: str, tags: list[str] | None = None) -> str:
    """Store an experience for future recall (async-safe best-effort)."""
    c = _client()
    payload = {"content": text, "tags": tags or ["oktimas"]}
    ml.mem_add(f"HS-retain: {text[:100]}", ns="hindsight")
    if c is None:
        return f"🧠 retained locally (bank offline): {text[:80]}"
    try:
        r = c.create_memory(payload)
        return f"🧠 banked: {json.dumps(r, default=str)[:140]}"
    except Exception as e:  # noqa: BLE001
        return f"🧠 local-only (bank error {str(e)[:60]}): {text[:60]}"


def hs_recall(query: str, k: int = 3) -> str:
    c = _client()
    if c is None:
        rows = ml.mem_search(query, ns="hindsight", k=k)
        return f"🧠 local recall ({len(str(rows).splitlines())} hits)\n{str(rows)[:300]}"
    try:
        r = c.search(query, limit=k)
        return f"🧠 learned recall:\n{json.dumps(r, default=str)[:400]}"
    except Exception as e:  # noqa: BLE001
        return f"🧠 fallback local: {str(e)[:80]}"


def hs_command(text: str = "") -> str:
    t = (text or "").strip()
    if t.startswith("retain "):
        return hs_retain(t[7:])
    if t.startswith("recall "):
        return hs_recall(t[7:])
    if t == "status":
        return f"🧠 hindsight: {'bank-connected' if is_available() else 'local-mode (bank offline)'}"
    return ("🧠 HINDSIGHT MEMORY\n retain <text>  — store experience\n"
            " recall <query> — learned search\n status")


__all__ = ["is_available", "hs_retain", "hs_recall", "hs_command"]
