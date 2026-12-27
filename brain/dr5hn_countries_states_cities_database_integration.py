"""dr5hn/countries-states-cities-database integration for OKTIMAS.

dr5hn/countries-states-cities-database (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dr5hn/countries-states-cities-database

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DR5HN_COUNTRIES_STATES_CITIES_DATABASE_URL',)
_DR5HN_COUNTRIES_STATES_CITIES_DATABASE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DR5HN_COUNTRIES_STATES_CITIES_DATABASE_ENDPOINT = _val
        break
_DR5HN_COUNTRIES_STATES_CITIES_DATABASE_AVAILABLE = bool(_DR5HN_COUNTRIES_STATES_CITIES_DATABASE_ENDPOINT)
_DR5HN_COUNTRIES_STATES_CITIES_DATABASE_IMPORT_ERROR = None if _DR5HN_COUNTRIES_STATES_CITIES_DATABASE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dr5hn/countries-states-cities-database adapter"
)


_logger = logging.getLogger("oktimas.dr5hn_countries_states_cities_database")


def is_dr5hn_countries_states_cities_database_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DR5HN_COUNTRIES_STATES_CITIES_DATABASE_AVAILABLE


def dr5hn_countries_states_cities_database_memory_add(text: str, namespace: str = "dr5hn_countries_states_cities_database") -> str:
    """Store a note in the OKTIMAS memory layer under the dr5hn/countries-states-cities-database namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dr5hn_countries_states_cities_database_memory_search(query: str, namespace: str = "dr5hn_countries_states_cities_database", k: int = 3) -> list:
    """Search OKTIMAS memory for dr5hn/countries-states-cities-database notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dr5hn_countries_states_cities_database_get_info() -> dict:
    """Return dr5hn/countries-states-cities-database integration info for discovery/registry."""
    return {
        "name": "dr5hn/countries-states-cities-database",
        "repo": "https://github.com/dr5hn/countries-states-cities-database",
        "license": "unverified",
        "kind": "adapter",
        "available": _DR5HN_COUNTRIES_STATES_CITIES_DATABASE_AVAILABLE,
        "load_error": _DR5HN_COUNTRIES_STATES_CITIES_DATABASE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dr5hn_countries_states_cities_database_available",
            "dr5hn_countries_states_cities_database_memory_add",
            "dr5hn_countries_states_cities_database_memory_search",
        ],
    }


__all__ = [
    "is_dr5hn_countries_states_cities_database_available",
    "dr5hn_countries_states_cities_database_memory_add",
    "dr5hn_countries_states_cities_database_memory_search",
    "dr5hn_countries_states_cities_database_get_info",
]

if _DR5HN_COUNTRIES_STATES_CITIES_DATABASE_AVAILABLE:
    _logger.info("dr5hn/countries-states-cities-database adapter configured")
else:
    _logger.debug("dr5hn/countries-states-cities-database adapter not configured")
