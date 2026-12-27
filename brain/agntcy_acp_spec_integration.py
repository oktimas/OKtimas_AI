"""AGNTCY ACP Spec integration for OKTIMAS.

AGNTCY ACP Spec (unverified) [221] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/agntcy/acp-spec

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGNTCY_ACP_SPEC_URL',)
_AGNTCY_ACP_SPEC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGNTCY_ACP_SPEC_ENDPOINT = _val
        break
_AGNTCY_ACP_SPEC_AVAILABLE = bool(_AGNTCY_ACP_SPEC_ENDPOINT)
_AGNTCY_ACP_SPEC_IMPORT_ERROR = None if _AGNTCY_ACP_SPEC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AGNTCY ACP Spec adapter"
)


_logger = logging.getLogger("oktimas.agntcy_acp_spec")


def is_agntcy_acp_spec_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGNTCY_ACP_SPEC_AVAILABLE


def agntcy_acp_spec_memory_add(text: str, namespace: str = "agntcy_acp_spec") -> str:
    """Store a note in the OKTIMAS memory layer under the AGNTCY ACP Spec namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agntcy_acp_spec_memory_search(query: str, namespace: str = "agntcy_acp_spec", k: int = 3) -> list:
    """Search OKTIMAS memory for AGNTCY ACP Spec notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agntcy_acp_spec_get_info() -> dict:
    """Return AGNTCY ACP Spec integration info for discovery/registry."""
    return {
        "name": "AGNTCY ACP Spec",
        "repo": "https://github.com/agntcy/acp-spec",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGNTCY_ACP_SPEC_AVAILABLE,
        "load_error": _AGNTCY_ACP_SPEC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agntcy_acp_spec_available",
            "agntcy_acp_spec_memory_add",
            "agntcy_acp_spec_memory_search",
        ],
    }


__all__ = [
    "is_agntcy_acp_spec_available",
    "agntcy_acp_spec_memory_add",
    "agntcy_acp_spec_memory_search",
    "agntcy_acp_spec_get_info",
]

if _AGNTCY_ACP_SPEC_AVAILABLE:
    _logger.info("AGNTCY ACP Spec adapter configured")
else:
    _logger.debug("AGNTCY ACP Spec adapter not configured")
