"""ACP (BeeAI) integration for OKTIMAS.

ACP (BeeAI) (unverified) [220] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/i-am-bee/acp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ACP_BEEAI_URL',)
_ACP_BEEAI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ACP_BEEAI_ENDPOINT = _val
        break
_ACP_BEEAI_AVAILABLE = bool(_ACP_BEEAI_ENDPOINT)
_ACP_BEEAI_IMPORT_ERROR = None if _ACP_BEEAI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ACP (BeeAI) adapter"
)


_logger = logging.getLogger("oktimas.acp_beeai")


def is_acp_beeai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ACP_BEEAI_AVAILABLE


def acp_beeai_memory_add(text: str, namespace: str = "acp_beeai") -> str:
    """Store a note in the OKTIMAS memory layer under the ACP (BeeAI) namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def acp_beeai_memory_search(query: str, namespace: str = "acp_beeai", k: int = 3) -> list:
    """Search OKTIMAS memory for ACP (BeeAI) notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def acp_beeai_get_info() -> dict:
    """Return ACP (BeeAI) integration info for discovery/registry."""
    return {
        "name": "ACP (BeeAI)",
        "repo": "https://github.com/i-am-bee/acp",
        "license": "unverified",
        "kind": "adapter",
        "available": _ACP_BEEAI_AVAILABLE,
        "load_error": _ACP_BEEAI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_acp_beeai_available",
            "acp_beeai_memory_add",
            "acp_beeai_memory_search",
        ],
    }


__all__ = [
    "is_acp_beeai_available",
    "acp_beeai_memory_add",
    "acp_beeai_memory_search",
    "acp_beeai_get_info",
]

if _ACP_BEEAI_AVAILABLE:
    _logger.info("ACP (BeeAI) adapter configured")
else:
    _logger.debug("ACP (BeeAI) adapter not configured")
