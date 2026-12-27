"""simple-sales-gpt integration for OKTIMAS.

simple-sales-gpt (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bofoii/simple-sales-gpt

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SIMPLE_SALES_GPT_URL',)
_SIMPLE_SALES_GPT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SIMPLE_SALES_GPT_ENDPOINT = _val
        break
_SIMPLE_SALES_GPT_AVAILABLE = bool(_SIMPLE_SALES_GPT_ENDPOINT)
_SIMPLE_SALES_GPT_IMPORT_ERROR = None if _SIMPLE_SALES_GPT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the simple-sales-gpt adapter"
)


_logger = logging.getLogger("oktimas.simple_sales_gpt")


def is_simple_sales_gpt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SIMPLE_SALES_GPT_AVAILABLE


def simple_sales_gpt_memory_add(text: str, namespace: str = "simple_sales_gpt") -> str:
    """Store a note in the OKTIMAS memory layer under the simple-sales-gpt namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def simple_sales_gpt_memory_search(query: str, namespace: str = "simple_sales_gpt", k: int = 3) -> list:
    """Search OKTIMAS memory for simple-sales-gpt notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def simple_sales_gpt_get_info() -> dict:
    """Return simple-sales-gpt integration info for discovery/registry."""
    return {
        "name": "simple-sales-gpt",
        "repo": "https://github.com/bofoii/simple-sales-gpt",
        "license": "unverified",
        "kind": "adapter",
        "available": _SIMPLE_SALES_GPT_AVAILABLE,
        "load_error": _SIMPLE_SALES_GPT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_simple_sales_gpt_available",
            "simple_sales_gpt_memory_add",
            "simple_sales_gpt_memory_search",
        ],
    }


__all__ = [
    "is_simple_sales_gpt_available",
    "simple_sales_gpt_memory_add",
    "simple_sales_gpt_memory_search",
    "simple_sales_gpt_get_info",
]

if _SIMPLE_SALES_GPT_AVAILABLE:
    _logger.info("simple-sales-gpt adapter configured")
else:
    _logger.debug("simple-sales-gpt adapter not configured")
