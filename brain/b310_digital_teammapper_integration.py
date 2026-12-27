"""b310-digital/teammapper integration for OKTIMAS.

b310-digital/teammapper (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/b310-digital/teammapper

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('B310_DIGITAL_TEAMMAPPER_URL',)
_B310_DIGITAL_TEAMMAPPER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _B310_DIGITAL_TEAMMAPPER_ENDPOINT = _val
        break
_B310_DIGITAL_TEAMMAPPER_AVAILABLE = bool(_B310_DIGITAL_TEAMMAPPER_ENDPOINT)
_B310_DIGITAL_TEAMMAPPER_IMPORT_ERROR = None if _B310_DIGITAL_TEAMMAPPER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the b310-digital/teammapper adapter"
)


_logger = logging.getLogger("oktimas.b310_digital_teammapper")


def is_b310_digital_teammapper_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _B310_DIGITAL_TEAMMAPPER_AVAILABLE


def b310_digital_teammapper_memory_add(text: str, namespace: str = "b310_digital_teammapper") -> str:
    """Store a note in the OKTIMAS memory layer under the b310-digital/teammapper namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def b310_digital_teammapper_memory_search(query: str, namespace: str = "b310_digital_teammapper", k: int = 3) -> list:
    """Search OKTIMAS memory for b310-digital/teammapper notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def b310_digital_teammapper_get_info() -> dict:
    """Return b310-digital/teammapper integration info for discovery/registry."""
    return {
        "name": "b310-digital/teammapper",
        "repo": "https://github.com/b310-digital/teammapper",
        "license": "unverified",
        "kind": "adapter",
        "available": _B310_DIGITAL_TEAMMAPPER_AVAILABLE,
        "load_error": _B310_DIGITAL_TEAMMAPPER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_b310_digital_teammapper_available",
            "b310_digital_teammapper_memory_add",
            "b310_digital_teammapper_memory_search",
        ],
    }


__all__ = [
    "is_b310_digital_teammapper_available",
    "b310_digital_teammapper_memory_add",
    "b310_digital_teammapper_memory_search",
    "b310_digital_teammapper_get_info",
]

if _B310_DIGITAL_TEAMMAPPER_AVAILABLE:
    _logger.info("b310-digital/teammapper adapter configured")
else:
    _logger.debug("b310-digital/teammapper adapter not configured")
