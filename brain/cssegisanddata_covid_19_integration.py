"""CSSEGISandData/COVID-19 integration for OKTIMAS.

CSSEGISandData/COVID-19 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/CSSEGISandData/COVID-19

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CSSEGISANDDATA_COVID_19_URL',)
_CSSEGISANDDATA_COVID_19_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CSSEGISANDDATA_COVID_19_ENDPOINT = _val
        break
_CSSEGISANDDATA_COVID_19_AVAILABLE = bool(_CSSEGISANDDATA_COVID_19_ENDPOINT)
_CSSEGISANDDATA_COVID_19_IMPORT_ERROR = None if _CSSEGISANDDATA_COVID_19_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CSSEGISandData/COVID-19 adapter"
)


_logger = logging.getLogger("oktimas.cssegisanddata_covid_19")


def is_cssegisanddata_covid_19_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CSSEGISANDDATA_COVID_19_AVAILABLE


def cssegisanddata_covid_19_memory_add(text: str, namespace: str = "cssegisanddata_covid_19") -> str:
    """Store a note in the OKTIMAS memory layer under the CSSEGISandData/COVID-19 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cssegisanddata_covid_19_memory_search(query: str, namespace: str = "cssegisanddata_covid_19", k: int = 3) -> list:
    """Search OKTIMAS memory for CSSEGISandData/COVID-19 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cssegisanddata_covid_19_get_info() -> dict:
    """Return CSSEGISandData/COVID-19 integration info for discovery/registry."""
    return {
        "name": "CSSEGISandData/COVID-19",
        "repo": "https://github.com/CSSEGISandData/COVID-19",
        "license": "unverified",
        "kind": "adapter",
        "available": _CSSEGISANDDATA_COVID_19_AVAILABLE,
        "load_error": _CSSEGISANDDATA_COVID_19_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cssegisanddata_covid_19_available",
            "cssegisanddata_covid_19_memory_add",
            "cssegisanddata_covid_19_memory_search",
        ],
    }


__all__ = [
    "is_cssegisanddata_covid_19_available",
    "cssegisanddata_covid_19_memory_add",
    "cssegisanddata_covid_19_memory_search",
    "cssegisanddata_covid_19_get_info",
]

if _CSSEGISANDDATA_COVID_19_AVAILABLE:
    _logger.info("CSSEGISandData/COVID-19 adapter configured")
else:
    _logger.debug("CSSEGISandData/COVID-19 adapter not configured")
