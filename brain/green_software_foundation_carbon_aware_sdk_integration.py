"""Green-Software-Foundation/carbon-aware-sdk integration for OKTIMAS.

Green-Software-Foundation/carbon-aware-sdk (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/green-software-foundation/carbon-aware-sdk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GREEN_SOFTWARE_FOUNDATION_CARBON_AWARE_SDK_URL',)
_GREEN_SOFTWARE_FOUNDATION_CARBON_AWARE_SDK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GREEN_SOFTWARE_FOUNDATION_CARBON_AWARE_SDK_ENDPOINT = _val
        break
_GREEN_SOFTWARE_FOUNDATION_CARBON_AWARE_SDK_AVAILABLE = bool(_GREEN_SOFTWARE_FOUNDATION_CARBON_AWARE_SDK_ENDPOINT)
_GREEN_SOFTWARE_FOUNDATION_CARBON_AWARE_SDK_IMPORT_ERROR = None if _GREEN_SOFTWARE_FOUNDATION_CARBON_AWARE_SDK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Green-Software-Foundation/carbon-aware-sdk adapter"
)


_logger = logging.getLogger("oktimas.green_software_foundation_carbon_aware_sdk")


def is_green_software_foundation_carbon_aware_sdk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GREEN_SOFTWARE_FOUNDATION_CARBON_AWARE_SDK_AVAILABLE


def green_software_foundation_carbon_aware_sdk_memory_add(text: str, namespace: str = "green_software_foundation_carbon_aware_sdk") -> str:
    """Store a note in the OKTIMAS memory layer under the Green-Software-Foundation/carbon-aware-sdk namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def green_software_foundation_carbon_aware_sdk_memory_search(query: str, namespace: str = "green_software_foundation_carbon_aware_sdk", k: int = 3) -> list:
    """Search OKTIMAS memory for Green-Software-Foundation/carbon-aware-sdk notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def green_software_foundation_carbon_aware_sdk_get_info() -> dict:
    """Return Green-Software-Foundation/carbon-aware-sdk integration info for discovery/registry."""
    return {
        "name": "Green-Software-Foundation/carbon-aware-sdk",
        "repo": "https://github.com/green-software-foundation/carbon-aware-sdk",
        "license": "unverified",
        "kind": "adapter",
        "available": _GREEN_SOFTWARE_FOUNDATION_CARBON_AWARE_SDK_AVAILABLE,
        "load_error": _GREEN_SOFTWARE_FOUNDATION_CARBON_AWARE_SDK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_green_software_foundation_carbon_aware_sdk_available",
            "green_software_foundation_carbon_aware_sdk_memory_add",
            "green_software_foundation_carbon_aware_sdk_memory_search",
        ],
    }


__all__ = [
    "is_green_software_foundation_carbon_aware_sdk_available",
    "green_software_foundation_carbon_aware_sdk_memory_add",
    "green_software_foundation_carbon_aware_sdk_memory_search",
    "green_software_foundation_carbon_aware_sdk_get_info",
]

if _GREEN_SOFTWARE_FOUNDATION_CARBON_AWARE_SDK_AVAILABLE:
    _logger.info("Green-Software-Foundation/carbon-aware-sdk adapter configured")
else:
    _logger.debug("Green-Software-Foundation/carbon-aware-sdk adapter not configured")
