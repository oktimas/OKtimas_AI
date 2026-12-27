"""AnswerDotAI/llms-txt integration for OKTIMAS.

AnswerDotAI/llms-txt (Apache-2.0) [1655] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/AnswerDotAI/llms-txt

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LLMS_TXT_URL',)
_LLMS_TXT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LLMS_TXT_ENDPOINT = _val
        break
_LLMS_TXT_AVAILABLE = bool(_LLMS_TXT_ENDPOINT)
_LLMS_TXT_IMPORT_ERROR = None if _LLMS_TXT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AnswerDotAI/llms-txt adapter"
)


_logger = logging.getLogger("oktimas.llms_txt")


def is_llms_txt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LLMS_TXT_AVAILABLE


def llms_txt_memory_add(text: str, namespace: str = "llms_txt") -> str:
    """Store a note in the OKTIMAS memory layer under the AnswerDotAI/llms-txt namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llms_txt_memory_search(query: str, namespace: str = "llms_txt", k: int = 3) -> list:
    """Search OKTIMAS memory for AnswerDotAI/llms-txt notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llms_txt_get_info() -> dict:
    """Return AnswerDotAI/llms-txt integration info for discovery/registry."""
    return {
        "name": "AnswerDotAI/llms-txt",
        "repo": "https://github.com/AnswerDotAI/llms-txt",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _LLMS_TXT_AVAILABLE,
        "load_error": _LLMS_TXT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_llms_txt_available",
            "llms_txt_memory_add",
            "llms_txt_memory_search",
        ],
    }


__all__ = [
    "is_llms_txt_available",
    "llms_txt_memory_add",
    "llms_txt_memory_search",
    "llms_txt_get_info",
]

if _LLMS_TXT_AVAILABLE:
    _logger.info("AnswerDotAI/llms-txt adapter configured")
else:
    _logger.debug("AnswerDotAI/llms-txt adapter not configured")
