"""AI4Bharat/IndicLLMSuite integration for OKTIMAS.

AI4Bharat/IndicLLMSuite (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/AI4Bharat/IndicLLMSuite

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AI4BHARAT_INDICLLMSUITE_URL',)
_AI4BHARAT_INDICLLMSUITE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AI4BHARAT_INDICLLMSUITE_ENDPOINT = _val
        break
_AI4BHARAT_INDICLLMSUITE_AVAILABLE = bool(_AI4BHARAT_INDICLLMSUITE_ENDPOINT)
_AI4BHARAT_INDICLLMSUITE_IMPORT_ERROR = None if _AI4BHARAT_INDICLLMSUITE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AI4Bharat/IndicLLMSuite adapter"
)


_logger = logging.getLogger("oktimas.ai4bharat_indicllmsuite")


def is_ai4bharat_indicllmsuite_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AI4BHARAT_INDICLLMSUITE_AVAILABLE


def ai4bharat_indicllmsuite_memory_add(text: str, namespace: str = "ai4bharat_indicllmsuite") -> str:
    """Store a note in the OKTIMAS memory layer under the AI4Bharat/IndicLLMSuite namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ai4bharat_indicllmsuite_memory_search(query: str, namespace: str = "ai4bharat_indicllmsuite", k: int = 3) -> list:
    """Search OKTIMAS memory for AI4Bharat/IndicLLMSuite notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ai4bharat_indicllmsuite_get_info() -> dict:
    """Return AI4Bharat/IndicLLMSuite integration info for discovery/registry."""
    return {
        "name": "AI4Bharat/IndicLLMSuite",
        "repo": "https://github.com/AI4Bharat/IndicLLMSuite",
        "license": "unverified",
        "kind": "adapter",
        "available": _AI4BHARAT_INDICLLMSUITE_AVAILABLE,
        "load_error": _AI4BHARAT_INDICLLMSUITE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ai4bharat_indicllmsuite_available",
            "ai4bharat_indicllmsuite_memory_add",
            "ai4bharat_indicllmsuite_memory_search",
        ],
    }


__all__ = [
    "is_ai4bharat_indicllmsuite_available",
    "ai4bharat_indicllmsuite_memory_add",
    "ai4bharat_indicllmsuite_memory_search",
    "ai4bharat_indicllmsuite_get_info",
]

if _AI4BHARAT_INDICLLMSUITE_AVAILABLE:
    _logger.info("AI4Bharat/IndicLLMSuite adapter configured")
else:
    _logger.debug("AI4Bharat/IndicLLMSuite adapter not configured")
