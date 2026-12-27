"""hampusborgos/country-flags integration for OKTIMAS.

hampusborgos/country-flags (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hampusborgos/country-flags

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HAMPUSBORGOS_COUNTRY_FLAGS_URL',)
_HAMPUSBORGOS_COUNTRY_FLAGS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HAMPUSBORGOS_COUNTRY_FLAGS_ENDPOINT = _val
        break
_HAMPUSBORGOS_COUNTRY_FLAGS_AVAILABLE = bool(_HAMPUSBORGOS_COUNTRY_FLAGS_ENDPOINT)
_HAMPUSBORGOS_COUNTRY_FLAGS_IMPORT_ERROR = None if _HAMPUSBORGOS_COUNTRY_FLAGS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the hampusborgos/country-flags adapter"
)


_logger = logging.getLogger("oktimas.hampusborgos_country_flags")


def is_hampusborgos_country_flags_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HAMPUSBORGOS_COUNTRY_FLAGS_AVAILABLE


def hampusborgos_country_flags_memory_add(text: str, namespace: str = "hampusborgos_country_flags") -> str:
    """Store a note in the OKTIMAS memory layer under the hampusborgos/country-flags namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hampusborgos_country_flags_memory_search(query: str, namespace: str = "hampusborgos_country_flags", k: int = 3) -> list:
    """Search OKTIMAS memory for hampusborgos/country-flags notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hampusborgos_country_flags_get_info() -> dict:
    """Return hampusborgos/country-flags integration info for discovery/registry."""
    return {
        "name": "hampusborgos/country-flags",
        "repo": "https://github.com/hampusborgos/country-flags",
        "license": "unverified",
        "kind": "adapter",
        "available": _HAMPUSBORGOS_COUNTRY_FLAGS_AVAILABLE,
        "load_error": _HAMPUSBORGOS_COUNTRY_FLAGS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hampusborgos_country_flags_available",
            "hampusborgos_country_flags_memory_add",
            "hampusborgos_country_flags_memory_search",
        ],
    }


__all__ = [
    "is_hampusborgos_country_flags_available",
    "hampusborgos_country_flags_memory_add",
    "hampusborgos_country_flags_memory_search",
    "hampusborgos_country_flags_get_info",
]

if _HAMPUSBORGOS_COUNTRY_FLAGS_AVAILABLE:
    _logger.info("hampusborgos/country-flags adapter configured")
else:
    _logger.debug("hampusborgos/country-flags adapter not configured")
