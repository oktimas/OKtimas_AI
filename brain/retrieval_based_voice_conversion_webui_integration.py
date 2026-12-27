"""RVC-Project/Retrieval-based-Voice-Conversion-WebUI integration for OKTIMAS.

RVC-Project/Retrieval-based-Voice-Conversion-WebUI (MIT) [1639] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/RVC-Project/Retrieval-based-Voice-Conversion-WebUI

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RETRIEVAL_BASED_VOICE_CONVERSION_WEBUI_URL',)
_RETRIEVAL_BASED_VOICE_CONVERSION_WEBUI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RETRIEVAL_BASED_VOICE_CONVERSION_WEBUI_ENDPOINT = _val
        break
_RETRIEVAL_BASED_VOICE_CONVERSION_WEBUI_AVAILABLE = bool(_RETRIEVAL_BASED_VOICE_CONVERSION_WEBUI_ENDPOINT)
_RETRIEVAL_BASED_VOICE_CONVERSION_WEBUI_IMPORT_ERROR = None if _RETRIEVAL_BASED_VOICE_CONVERSION_WEBUI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RVC-Project/Retrieval-based-Voice-Conversion-WebUI adapter"
)


_logger = logging.getLogger("oktimas.retrieval_based_voice_conversion_webui")


def is_retrieval_based_voice_conversion_webui_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RETRIEVAL_BASED_VOICE_CONVERSION_WEBUI_AVAILABLE


def retrieval_based_voice_conversion_webui_memory_add(text: str, namespace: str = "retrieval_based_voice_conversion_webui") -> str:
    """Store a note in the OKTIMAS memory layer under the RVC-Project/Retrieval-based-Voice-Conversion-WebUI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def retrieval_based_voice_conversion_webui_memory_search(query: str, namespace: str = "retrieval_based_voice_conversion_webui", k: int = 3) -> list:
    """Search OKTIMAS memory for RVC-Project/Retrieval-based-Voice-Conversion-WebUI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def retrieval_based_voice_conversion_webui_get_info() -> dict:
    """Return RVC-Project/Retrieval-based-Voice-Conversion-WebUI integration info for discovery/registry."""
    return {
        "name": "RVC-Project/Retrieval-based-Voice-Conversion-WebUI",
        "repo": "https://github.com/RVC-Project/Retrieval-based-Voice-Conversion-WebUI",
        "license": "MIT",
        "kind": "adapter",
        "available": _RETRIEVAL_BASED_VOICE_CONVERSION_WEBUI_AVAILABLE,
        "load_error": _RETRIEVAL_BASED_VOICE_CONVERSION_WEBUI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_retrieval_based_voice_conversion_webui_available",
            "retrieval_based_voice_conversion_webui_memory_add",
            "retrieval_based_voice_conversion_webui_memory_search",
        ],
    }


__all__ = [
    "is_retrieval_based_voice_conversion_webui_available",
    "retrieval_based_voice_conversion_webui_memory_add",
    "retrieval_based_voice_conversion_webui_memory_search",
    "retrieval_based_voice_conversion_webui_get_info",
]

if _RETRIEVAL_BASED_VOICE_CONVERSION_WEBUI_AVAILABLE:
    _logger.info("RVC-Project/Retrieval-based-Voice-Conversion-WebUI adapter configured")
else:
    _logger.debug("RVC-Project/Retrieval-based-Voice-Conversion-WebUI adapter not configured")
