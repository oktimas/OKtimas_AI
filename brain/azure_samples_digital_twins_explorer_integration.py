"""Azure-Samples/digital-twins-explorer integration for OKTIMAS.

Azure-Samples/digital-twins-explorer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/azure-samples/digital-twins-explorer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AZURE_SAMPLES_DIGITAL_TWINS_EXPLORER_URL',)
_AZURE_SAMPLES_DIGITAL_TWINS_EXPLORER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AZURE_SAMPLES_DIGITAL_TWINS_EXPLORER_ENDPOINT = _val
        break
_AZURE_SAMPLES_DIGITAL_TWINS_EXPLORER_AVAILABLE = bool(_AZURE_SAMPLES_DIGITAL_TWINS_EXPLORER_ENDPOINT)
_AZURE_SAMPLES_DIGITAL_TWINS_EXPLORER_IMPORT_ERROR = None if _AZURE_SAMPLES_DIGITAL_TWINS_EXPLORER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Azure-Samples/digital-twins-explorer adapter"
)


_logger = logging.getLogger("oktimas.azure_samples_digital_twins_explorer")


def is_azure_samples_digital_twins_explorer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AZURE_SAMPLES_DIGITAL_TWINS_EXPLORER_AVAILABLE


def azure_samples_digital_twins_explorer_memory_add(text: str, namespace: str = "azure_samples_digital_twins_explorer") -> str:
    """Store a note in the OKTIMAS memory layer under the Azure-Samples/digital-twins-explorer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def azure_samples_digital_twins_explorer_memory_search(query: str, namespace: str = "azure_samples_digital_twins_explorer", k: int = 3) -> list:
    """Search OKTIMAS memory for Azure-Samples/digital-twins-explorer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def azure_samples_digital_twins_explorer_get_info() -> dict:
    """Return Azure-Samples/digital-twins-explorer integration info for discovery/registry."""
    return {
        "name": "Azure-Samples/digital-twins-explorer",
        "repo": "https://github.com/azure-samples/digital-twins-explorer",
        "license": "unverified",
        "kind": "adapter",
        "available": _AZURE_SAMPLES_DIGITAL_TWINS_EXPLORER_AVAILABLE,
        "load_error": _AZURE_SAMPLES_DIGITAL_TWINS_EXPLORER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_azure_samples_digital_twins_explorer_available",
            "azure_samples_digital_twins_explorer_memory_add",
            "azure_samples_digital_twins_explorer_memory_search",
        ],
    }


__all__ = [
    "is_azure_samples_digital_twins_explorer_available",
    "azure_samples_digital_twins_explorer_memory_add",
    "azure_samples_digital_twins_explorer_memory_search",
    "azure_samples_digital_twins_explorer_get_info",
]

if _AZURE_SAMPLES_DIGITAL_TWINS_EXPLORER_AVAILABLE:
    _logger.info("Azure-Samples/digital-twins-explorer adapter configured")
else:
    _logger.debug("Azure-Samples/digital-twins-explorer adapter not configured")
