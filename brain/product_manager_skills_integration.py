"""Product-Manager-Skills integration for OKTIMAS.

Product-Manager-Skills (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/deanpeters/product-manager-skills

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PRODUCT_MANAGER_SKILLS_URL',)
_PRODUCT_MANAGER_SKILLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PRODUCT_MANAGER_SKILLS_ENDPOINT = _val
        break
_PRODUCT_MANAGER_SKILLS_AVAILABLE = bool(_PRODUCT_MANAGER_SKILLS_ENDPOINT)
_PRODUCT_MANAGER_SKILLS_IMPORT_ERROR = None if _PRODUCT_MANAGER_SKILLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Product-Manager-Skills adapter"
)


_logger = logging.getLogger("oktimas.product_manager_skills")


def is_product_manager_skills_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PRODUCT_MANAGER_SKILLS_AVAILABLE


def product_manager_skills_memory_add(text: str, namespace: str = "product_manager_skills") -> str:
    """Store a note in the OKTIMAS memory layer under the Product-Manager-Skills namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def product_manager_skills_memory_search(query: str, namespace: str = "product_manager_skills", k: int = 3) -> list:
    """Search OKTIMAS memory for Product-Manager-Skills notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def product_manager_skills_get_info() -> dict:
    """Return Product-Manager-Skills integration info for discovery/registry."""
    return {
        "name": "Product-Manager-Skills",
        "repo": "https://github.com/deanpeters/product-manager-skills",
        "license": "unverified",
        "kind": "adapter",
        "available": _PRODUCT_MANAGER_SKILLS_AVAILABLE,
        "load_error": _PRODUCT_MANAGER_SKILLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_product_manager_skills_available",
            "product_manager_skills_memory_add",
            "product_manager_skills_memory_search",
        ],
    }


__all__ = [
    "is_product_manager_skills_available",
    "product_manager_skills_memory_add",
    "product_manager_skills_memory_search",
    "product_manager_skills_get_info",
]

if _PRODUCT_MANAGER_SKILLS_AVAILABLE:
    _logger.info("Product-Manager-Skills adapter configured")
else:
    _logger.debug("Product-Manager-Skills adapter not configured")
