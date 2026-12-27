"""Bioconda Recipes integration for OKTIMAS.

Bioconda Recipes (unverified) [1017] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bioconda/bioconda-recipes

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_BIOCONDA_RECIPES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BIOCONDA_RECIPES_ENDPOINT = _val
        break
_BIOCONDA_RECIPES_AVAILABLE = bool(_BIOCONDA_RECIPES_ENDPOINT)
_BIOCONDA_RECIPES_IMPORT_ERROR = None if _BIOCONDA_RECIPES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Bioconda Recipes adapter"
)


_logger = logging.getLogger("oktimas.bioconda_recipes")


def is_bioconda_recipes_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BIOCONDA_RECIPES_AVAILABLE


def bioconda_recipes_memory_add(text: str, namespace: str = "bioconda_recipes") -> str:
    """Store a note in the OKTIMAS memory layer under the Bioconda Recipes namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bioconda_recipes_memory_search(query: str, namespace: str = "bioconda_recipes", k: int = 3) -> list:
    """Search OKTIMAS memory for Bioconda Recipes notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bioconda_recipes_get_info() -> dict:
    """Return Bioconda Recipes integration info for discovery/registry."""
    return {
        "name": "Bioconda Recipes",
        "repo": "https://github.com/bioconda/bioconda-recipes",
        "license": "unverified",
        "kind": "adapter",
        "available": _BIOCONDA_RECIPES_AVAILABLE,
        "load_error": _BIOCONDA_RECIPES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bioconda_recipes_available",
            "bioconda_recipes_memory_add",
            "bioconda_recipes_memory_search",
        ],
    }


__all__ = [
    "is_bioconda_recipes_available",
    "bioconda_recipes_memory_add",
    "bioconda_recipes_memory_search",
    "bioconda_recipes_get_info",
]

if _BIOCONDA_RECIPES_AVAILABLE:
    _logger.info("Bioconda Recipes adapter configured")
else:
    _logger.debug("Bioconda Recipes adapter not configured")
