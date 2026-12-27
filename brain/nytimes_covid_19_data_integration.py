"""nytimes/covid-19-data integration for OKTIMAS.

nytimes/covid-19-data (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nytimes/covid-19-data

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NYTIMES_COVID_19_DATA_URL',)
_NYTIMES_COVID_19_DATA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NYTIMES_COVID_19_DATA_ENDPOINT = _val
        break
_NYTIMES_COVID_19_DATA_AVAILABLE = bool(_NYTIMES_COVID_19_DATA_ENDPOINT)
_NYTIMES_COVID_19_DATA_IMPORT_ERROR = None if _NYTIMES_COVID_19_DATA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nytimes/covid-19-data adapter"
)


_logger = logging.getLogger("oktimas.nytimes_covid_19_data")


def is_nytimes_covid_19_data_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NYTIMES_COVID_19_DATA_AVAILABLE


def nytimes_covid_19_data_memory_add(text: str, namespace: str = "nytimes_covid_19_data") -> str:
    """Store a note in the OKTIMAS memory layer under the nytimes/covid-19-data namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nytimes_covid_19_data_memory_search(query: str, namespace: str = "nytimes_covid_19_data", k: int = 3) -> list:
    """Search OKTIMAS memory for nytimes/covid-19-data notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nytimes_covid_19_data_get_info() -> dict:
    """Return nytimes/covid-19-data integration info for discovery/registry."""
    return {
        "name": "nytimes/covid-19-data",
        "repo": "https://github.com/nytimes/covid-19-data",
        "license": "unverified",
        "kind": "adapter",
        "available": _NYTIMES_COVID_19_DATA_AVAILABLE,
        "load_error": _NYTIMES_COVID_19_DATA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nytimes_covid_19_data_available",
            "nytimes_covid_19_data_memory_add",
            "nytimes_covid_19_data_memory_search",
        ],
    }


__all__ = [
    "is_nytimes_covid_19_data_available",
    "nytimes_covid_19_data_memory_add",
    "nytimes_covid_19_data_memory_search",
    "nytimes_covid_19_data_get_info",
]

if _NYTIMES_COVID_19_DATA_AVAILABLE:
    _logger.info("nytimes/covid-19-data adapter configured")
else:
    _logger.debug("nytimes/covid-19-data adapter not configured")
