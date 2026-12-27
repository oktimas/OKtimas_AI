"""sip-to-ai integration for OKTIMAS.

sip-to-ai (Apache-2.0) [46] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aicc2025/sip-to-ai

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SIP_TO_AI_I_URL',)
_SIP_TO_AI_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SIP_TO_AI_I_ENDPOINT = _val
        break
_SIP_TO_AI_I_AVAILABLE = bool(_SIP_TO_AI_I_ENDPOINT)
_SIP_TO_AI_I_IMPORT_ERROR = None if _SIP_TO_AI_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the sip-to-ai adapter"
)


_logger = logging.getLogger("oktimas.sip_to_ai_i")


def is_sip_to_ai_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SIP_TO_AI_I_AVAILABLE


def sip_to_ai_i_memory_add(text: str, namespace: str = "sip_to_ai_i") -> str:
    """Store a note in the OKTIMAS memory layer under the sip-to-ai namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sip_to_ai_i_memory_search(query: str, namespace: str = "sip_to_ai_i", k: int = 3) -> list:
    """Search OKTIMAS memory for sip-to-ai notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sip_to_ai_i_get_info() -> dict:
    """Return sip-to-ai integration info for discovery/registry."""
    return {
        "name": "sip-to-ai",
        "repo": "https://github.com/aicc2025/sip-to-ai",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _SIP_TO_AI_I_AVAILABLE,
        "load_error": _SIP_TO_AI_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sip_to_ai_i_available",
            "sip_to_ai_i_memory_add",
            "sip_to_ai_i_memory_search",
        ],
    }


__all__ = [
    "is_sip_to_ai_i_available",
    "sip_to_ai_i_memory_add",
    "sip_to_ai_i_memory_search",
    "sip_to_ai_i_get_info",
]

if _SIP_TO_AI_I_AVAILABLE:
    _logger.info("sip-to-ai adapter configured")
else:
    _logger.debug("sip-to-ai adapter not configured")
