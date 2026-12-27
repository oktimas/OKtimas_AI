"""digital-marketing-pro integration for OKTIMAS.

digital-marketing-pro (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/indranilbanerjee/digital-marketing-pro

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DIGITAL_MARKETING_PRO_URL',)
_DIGITAL_MARKETING_PRO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DIGITAL_MARKETING_PRO_ENDPOINT = _val
        break
_DIGITAL_MARKETING_PRO_AVAILABLE = bool(_DIGITAL_MARKETING_PRO_ENDPOINT)
_DIGITAL_MARKETING_PRO_IMPORT_ERROR = None if _DIGITAL_MARKETING_PRO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the digital-marketing-pro adapter"
)


_logger = logging.getLogger("oktimas.digital_marketing_pro")


def is_digital_marketing_pro_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DIGITAL_MARKETING_PRO_AVAILABLE


def digital_marketing_pro_memory_add(text: str, namespace: str = "digital_marketing_pro") -> str:
    """Store a note in the OKTIMAS memory layer under the digital-marketing-pro namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def digital_marketing_pro_memory_search(query: str, namespace: str = "digital_marketing_pro", k: int = 3) -> list:
    """Search OKTIMAS memory for digital-marketing-pro notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def digital_marketing_pro_get_info() -> dict:
    """Return digital-marketing-pro integration info for discovery/registry."""
    return {
        "name": "digital-marketing-pro",
        "repo": "https://github.com/indranilbanerjee/digital-marketing-pro",
        "license": "unverified",
        "kind": "adapter",
        "available": _DIGITAL_MARKETING_PRO_AVAILABLE,
        "load_error": _DIGITAL_MARKETING_PRO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_digital_marketing_pro_available",
            "digital_marketing_pro_memory_add",
            "digital_marketing_pro_memory_search",
        ],
    }


__all__ = [
    "is_digital_marketing_pro_available",
    "digital_marketing_pro_memory_add",
    "digital_marketing_pro_memory_search",
    "digital_marketing_pro_get_info",
]

if _DIGITAL_MARKETING_PRO_AVAILABLE:
    _logger.info("digital-marketing-pro adapter configured")
else:
    _logger.debug("digital-marketing-pro adapter not configured")
