"""smart-on-fhir/health-cards integration for OKTIMAS.

smart-on-fhir/health-cards (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/smart-on-fhir/health-cards

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SMART_ON_FHIR_HEALTH_CARDS_URL',)
_SMART_ON_FHIR_HEALTH_CARDS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SMART_ON_FHIR_HEALTH_CARDS_ENDPOINT = _val
        break
_SMART_ON_FHIR_HEALTH_CARDS_AVAILABLE = bool(_SMART_ON_FHIR_HEALTH_CARDS_ENDPOINT)
_SMART_ON_FHIR_HEALTH_CARDS_IMPORT_ERROR = None if _SMART_ON_FHIR_HEALTH_CARDS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the smart-on-fhir/health-cards adapter"
)


_logger = logging.getLogger("oktimas.smart_on_fhir_health_cards")


def is_smart_on_fhir_health_cards_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SMART_ON_FHIR_HEALTH_CARDS_AVAILABLE


def smart_on_fhir_health_cards_memory_add(text: str, namespace: str = "smart_on_fhir_health_cards") -> str:
    """Store a note in the OKTIMAS memory layer under the smart-on-fhir/health-cards namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def smart_on_fhir_health_cards_memory_search(query: str, namespace: str = "smart_on_fhir_health_cards", k: int = 3) -> list:
    """Search OKTIMAS memory for smart-on-fhir/health-cards notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def smart_on_fhir_health_cards_get_info() -> dict:
    """Return smart-on-fhir/health-cards integration info for discovery/registry."""
    return {
        "name": "smart-on-fhir/health-cards",
        "repo": "https://github.com/smart-on-fhir/health-cards",
        "license": "unverified",
        "kind": "adapter",
        "available": _SMART_ON_FHIR_HEALTH_CARDS_AVAILABLE,
        "load_error": _SMART_ON_FHIR_HEALTH_CARDS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_smart_on_fhir_health_cards_available",
            "smart_on_fhir_health_cards_memory_add",
            "smart_on_fhir_health_cards_memory_search",
        ],
    }


__all__ = [
    "is_smart_on_fhir_health_cards_available",
    "smart_on_fhir_health_cards_memory_add",
    "smart_on_fhir_health_cards_memory_search",
    "smart_on_fhir_health_cards_get_info",
]

if _SMART_ON_FHIR_HEALTH_CARDS_AVAILABLE:
    _logger.info("smart-on-fhir/health-cards adapter configured")
else:
    _logger.debug("smart-on-fhir/health-cards adapter not configured")
