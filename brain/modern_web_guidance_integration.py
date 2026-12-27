"""modern-web-guidance integration for OKTIMAS.

modern-web-guidance (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/GoogleChrome/modern-web-guidance

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MODERN_WEB_GUIDANCE_URL',)
_MODERN_WEB_GUIDANCE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MODERN_WEB_GUIDANCE_ENDPOINT = _val
        break
_MODERN_WEB_GUIDANCE_AVAILABLE = bool(_MODERN_WEB_GUIDANCE_ENDPOINT)
_MODERN_WEB_GUIDANCE_IMPORT_ERROR = None if _MODERN_WEB_GUIDANCE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the modern-web-guidance adapter"
)


_logger = logging.getLogger("oktimas.modern_web_guidance")


def is_modern_web_guidance_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MODERN_WEB_GUIDANCE_AVAILABLE


def modern_web_guidance_memory_add(text: str, namespace: str = "modern_web_guidance") -> str:
    """Store a note in the OKTIMAS memory layer under the modern-web-guidance namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def modern_web_guidance_memory_search(query: str, namespace: str = "modern_web_guidance", k: int = 3) -> list:
    """Search OKTIMAS memory for modern-web-guidance notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def modern_web_guidance_get_info() -> dict:
    """Return modern-web-guidance integration info for discovery/registry."""
    return {
        "name": "modern-web-guidance",
        "repo": "https://github.com/GoogleChrome/modern-web-guidance",
        "license": "unverified",
        "kind": "adapter",
        "available": _MODERN_WEB_GUIDANCE_AVAILABLE,
        "load_error": _MODERN_WEB_GUIDANCE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_modern_web_guidance_available",
            "modern_web_guidance_memory_add",
            "modern_web_guidance_memory_search",
        ],
    }


__all__ = [
    "is_modern_web_guidance_available",
    "modern_web_guidance_memory_add",
    "modern_web_guidance_memory_search",
    "modern_web_guidance_get_info",
]

if _MODERN_WEB_GUIDANCE_AVAILABLE:
    _logger.info("modern-web-guidance adapter configured")
else:
    _logger.debug("modern-web-guidance adapter not configured")
