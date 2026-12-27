"""BradyFU/Awesome-Multimodal-Large-Language-Models integration for OKTIMAS.

BradyFU/Awesome-Multimodal-Large-Language-Models (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bradyfu/awesome-multimodal-large-language-models

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BRADYFU_AWESOME_MULTIMODAL_LARGE_LANGUAGE_MODELS_URL',)
_BRADYFU_AWESOME_MULTIMODAL_LARGE_LANGUAGE_MODELS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BRADYFU_AWESOME_MULTIMODAL_LARGE_LANGUAGE_MODELS_ENDPOINT = _val
        break
_BRADYFU_AWESOME_MULTIMODAL_LARGE_LANGUAGE_MODELS_AVAILABLE = bool(_BRADYFU_AWESOME_MULTIMODAL_LARGE_LANGUAGE_MODELS_ENDPOINT)
_BRADYFU_AWESOME_MULTIMODAL_LARGE_LANGUAGE_MODELS_IMPORT_ERROR = None if _BRADYFU_AWESOME_MULTIMODAL_LARGE_LANGUAGE_MODELS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BradyFU/Awesome-Multimodal-Large-Language-Models adapter"
)


_logger = logging.getLogger("oktimas.bradyfu_awesome_multimodal_large_language_models")


def is_bradyfu_awesome_multimodal_large_language_models_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BRADYFU_AWESOME_MULTIMODAL_LARGE_LANGUAGE_MODELS_AVAILABLE


def bradyfu_awesome_multimodal_large_language_models_memory_add(text: str, namespace: str = "bradyfu_awesome_multimodal_large_language_models") -> str:
    """Store a note in the OKTIMAS memory layer under the BradyFU/Awesome-Multimodal-Large-Language-Models namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bradyfu_awesome_multimodal_large_language_models_memory_search(query: str, namespace: str = "bradyfu_awesome_multimodal_large_language_models", k: int = 3) -> list:
    """Search OKTIMAS memory for BradyFU/Awesome-Multimodal-Large-Language-Models notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bradyfu_awesome_multimodal_large_language_models_get_info() -> dict:
    """Return BradyFU/Awesome-Multimodal-Large-Language-Models integration info for discovery/registry."""
    return {
        "name": "BradyFU/Awesome-Multimodal-Large-Language-Models",
        "repo": "https://github.com/bradyfu/awesome-multimodal-large-language-models",
        "license": "unverified",
        "kind": "adapter",
        "available": _BRADYFU_AWESOME_MULTIMODAL_LARGE_LANGUAGE_MODELS_AVAILABLE,
        "load_error": _BRADYFU_AWESOME_MULTIMODAL_LARGE_LANGUAGE_MODELS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bradyfu_awesome_multimodal_large_language_models_available",
            "bradyfu_awesome_multimodal_large_language_models_memory_add",
            "bradyfu_awesome_multimodal_large_language_models_memory_search",
        ],
    }


__all__ = [
    "is_bradyfu_awesome_multimodal_large_language_models_available",
    "bradyfu_awesome_multimodal_large_language_models_memory_add",
    "bradyfu_awesome_multimodal_large_language_models_memory_search",
    "bradyfu_awesome_multimodal_large_language_models_get_info",
]

if _BRADYFU_AWESOME_MULTIMODAL_LARGE_LANGUAGE_MODELS_AVAILABLE:
    _logger.info("BradyFU/Awesome-Multimodal-Large-Language-Models adapter configured")
else:
    _logger.debug("BradyFU/Awesome-Multimodal-Large-Language-Models adapter not configured")
