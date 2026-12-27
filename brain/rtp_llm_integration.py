"""rtp-llm integration for OKTIMAS.

rtp-llm (Apache-2.0) [140] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/alibaba/rtp-llm

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RTP_LLM_URL',)
_RTP_LLM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RTP_LLM_ENDPOINT = _val
        break
_RTP_LLM_AVAILABLE = bool(_RTP_LLM_ENDPOINT)
_RTP_LLM_IMPORT_ERROR = None if _RTP_LLM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the rtp-llm adapter"
)


_logger = logging.getLogger("oktimas.rtp_llm")


def is_rtp_llm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RTP_LLM_AVAILABLE


def rtp_llm_memory_add(text: str, namespace: str = "rtp_llm") -> str:
    """Store a note in the OKTIMAS memory layer under the rtp-llm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rtp_llm_memory_search(query: str, namespace: str = "rtp_llm", k: int = 3) -> list:
    """Search OKTIMAS memory for rtp-llm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rtp_llm_get_info() -> dict:
    """Return rtp-llm integration info for discovery/registry."""
    return {
        "name": "rtp-llm",
        "repo": "https://github.com/alibaba/rtp-llm",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _RTP_LLM_AVAILABLE,
        "load_error": _RTP_LLM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rtp_llm_available",
            "rtp_llm_memory_add",
            "rtp_llm_memory_search",
        ],
    }


__all__ = [
    "is_rtp_llm_available",
    "rtp_llm_memory_add",
    "rtp_llm_memory_search",
    "rtp_llm_get_info",
]

if _RTP_LLM_AVAILABLE:
    _logger.info("rtp-llm adapter configured")
else:
    _logger.debug("rtp-llm adapter not configured")
