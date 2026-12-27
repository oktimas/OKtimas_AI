"""samayo/country-json integration for OKTIMAS.

samayo/country-json (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/samayo/country-json

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SAMAYO_COUNTRY_JSON_URL',)
_SAMAYO_COUNTRY_JSON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SAMAYO_COUNTRY_JSON_ENDPOINT = _val
        break
_SAMAYO_COUNTRY_JSON_AVAILABLE = bool(_SAMAYO_COUNTRY_JSON_ENDPOINT)
_SAMAYO_COUNTRY_JSON_IMPORT_ERROR = None if _SAMAYO_COUNTRY_JSON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the samayo/country-json adapter"
)


_logger = logging.getLogger("oktimas.samayo_country_json")


def is_samayo_country_json_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SAMAYO_COUNTRY_JSON_AVAILABLE


def samayo_country_json_memory_add(text: str, namespace: str = "samayo_country_json") -> str:
    """Store a note in the OKTIMAS memory layer under the samayo/country-json namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def samayo_country_json_memory_search(query: str, namespace: str = "samayo_country_json", k: int = 3) -> list:
    """Search OKTIMAS memory for samayo/country-json notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def samayo_country_json_get_info() -> dict:
    """Return samayo/country-json integration info for discovery/registry."""
    return {
        "name": "samayo/country-json",
        "repo": "https://github.com/samayo/country-json",
        "license": "unverified",
        "kind": "adapter",
        "available": _SAMAYO_COUNTRY_JSON_AVAILABLE,
        "load_error": _SAMAYO_COUNTRY_JSON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_samayo_country_json_available",
            "samayo_country_json_memory_add",
            "samayo_country_json_memory_search",
        ],
    }


__all__ = [
    "is_samayo_country_json_available",
    "samayo_country_json_memory_add",
    "samayo_country_json_memory_search",
    "samayo_country_json_get_info",
]

if _SAMAYO_COUNTRY_JSON_AVAILABLE:
    _logger.info("samayo/country-json adapter configured")
else:
    _logger.debug("samayo/country-json adapter not configured")
