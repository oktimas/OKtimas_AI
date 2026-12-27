"""RagaAI-Catalyst integration for OKTIMAS.

RagaAI-Catalyst (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/raga-ai-hub/ragaai-catalyst

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RAGAAI_CATALYST_URL',)
_RAGAAI_CATALYST_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RAGAAI_CATALYST_ENDPOINT = _val
        break
_RAGAAI_CATALYST_AVAILABLE = bool(_RAGAAI_CATALYST_ENDPOINT)
_RAGAAI_CATALYST_IMPORT_ERROR = None if _RAGAAI_CATALYST_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RagaAI-Catalyst adapter"
)


_logger = logging.getLogger("oktimas.ragaai_catalyst")


def is_ragaai_catalyst_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RAGAAI_CATALYST_AVAILABLE


def ragaai_catalyst_memory_add(text: str, namespace: str = "ragaai_catalyst") -> str:
    """Store a note in the OKTIMAS memory layer under the RagaAI-Catalyst namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ragaai_catalyst_memory_search(query: str, namespace: str = "ragaai_catalyst", k: int = 3) -> list:
    """Search OKTIMAS memory for RagaAI-Catalyst notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ragaai_catalyst_get_info() -> dict:
    """Return RagaAI-Catalyst integration info for discovery/registry."""
    return {
        "name": "RagaAI-Catalyst",
        "repo": "https://github.com/raga-ai-hub/ragaai-catalyst",
        "license": "unverified",
        "kind": "adapter",
        "available": _RAGAAI_CATALYST_AVAILABLE,
        "load_error": _RAGAAI_CATALYST_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ragaai_catalyst_available",
            "ragaai_catalyst_memory_add",
            "ragaai_catalyst_memory_search",
        ],
    }


__all__ = [
    "is_ragaai_catalyst_available",
    "ragaai_catalyst_memory_add",
    "ragaai_catalyst_memory_search",
    "ragaai_catalyst_get_info",
]

if _RAGAAI_CATALYST_AVAILABLE:
    _logger.info("RagaAI-Catalyst adapter configured")
else:
    _logger.debug("RagaAI-Catalyst adapter not configured")
