"""robbievanleeuwen/section-properties integration for OKTIMAS.

robbievanleeuwen/section-properties (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/robbievanleeuwen/section-properties

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ROBBIEVANLEEUWEN_SECTION_PROPERTIES_URL',)
_ROBBIEVANLEEUWEN_SECTION_PROPERTIES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ROBBIEVANLEEUWEN_SECTION_PROPERTIES_ENDPOINT = _val
        break
_ROBBIEVANLEEUWEN_SECTION_PROPERTIES_AVAILABLE = bool(_ROBBIEVANLEEUWEN_SECTION_PROPERTIES_ENDPOINT)
_ROBBIEVANLEEUWEN_SECTION_PROPERTIES_IMPORT_ERROR = None if _ROBBIEVANLEEUWEN_SECTION_PROPERTIES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the robbievanleeuwen/section-properties adapter"
)


_logger = logging.getLogger("oktimas.robbievanleeuwen_section_properties")


def is_robbievanleeuwen_section_properties_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ROBBIEVANLEEUWEN_SECTION_PROPERTIES_AVAILABLE


def robbievanleeuwen_section_properties_memory_add(text: str, namespace: str = "robbievanleeuwen_section_properties") -> str:
    """Store a note in the OKTIMAS memory layer under the robbievanleeuwen/section-properties namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def robbievanleeuwen_section_properties_memory_search(query: str, namespace: str = "robbievanleeuwen_section_properties", k: int = 3) -> list:
    """Search OKTIMAS memory for robbievanleeuwen/section-properties notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def robbievanleeuwen_section_properties_get_info() -> dict:
    """Return robbievanleeuwen/section-properties integration info for discovery/registry."""
    return {
        "name": "robbievanleeuwen/section-properties",
        "repo": "https://github.com/robbievanleeuwen/section-properties",
        "license": "unverified",
        "kind": "adapter",
        "available": _ROBBIEVANLEEUWEN_SECTION_PROPERTIES_AVAILABLE,
        "load_error": _ROBBIEVANLEEUWEN_SECTION_PROPERTIES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_robbievanleeuwen_section_properties_available",
            "robbievanleeuwen_section_properties_memory_add",
            "robbievanleeuwen_section_properties_memory_search",
        ],
    }


__all__ = [
    "is_robbievanleeuwen_section_properties_available",
    "robbievanleeuwen_section_properties_memory_add",
    "robbievanleeuwen_section_properties_memory_search",
    "robbievanleeuwen_section_properties_get_info",
]

if _ROBBIEVANLEEUWEN_SECTION_PROPERTIES_AVAILABLE:
    _logger.info("robbievanleeuwen/section-properties adapter configured")
else:
    _logger.debug("robbievanleeuwen/section-properties adapter not configured")
