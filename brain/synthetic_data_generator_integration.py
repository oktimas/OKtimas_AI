"""synthetic-data-generator integration for OKTIMAS.

synthetic-data-generator (Apache-2.0) [117] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hitsz-ids/synthetic-data-generator

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SYNTHETIC_DATA_GENERATOR_URL',)
_SYNTHETIC_DATA_GENERATOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SYNTHETIC_DATA_GENERATOR_ENDPOINT = _val
        break
_SYNTHETIC_DATA_GENERATOR_AVAILABLE = bool(_SYNTHETIC_DATA_GENERATOR_ENDPOINT)
_SYNTHETIC_DATA_GENERATOR_IMPORT_ERROR = None if _SYNTHETIC_DATA_GENERATOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the synthetic-data-generator adapter"
)


_logger = logging.getLogger("oktimas.synthetic_data_generator")


def is_synthetic_data_generator_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SYNTHETIC_DATA_GENERATOR_AVAILABLE


def synthetic_data_generator_memory_add(text: str, namespace: str = "synthetic_data_generator") -> str:
    """Store a note in the OKTIMAS memory layer under the synthetic-data-generator namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def synthetic_data_generator_memory_search(query: str, namespace: str = "synthetic_data_generator", k: int = 3) -> list:
    """Search OKTIMAS memory for synthetic-data-generator notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def synthetic_data_generator_get_info() -> dict:
    """Return synthetic-data-generator integration info for discovery/registry."""
    return {
        "name": "synthetic-data-generator",
        "repo": "https://github.com/hitsz-ids/synthetic-data-generator",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _SYNTHETIC_DATA_GENERATOR_AVAILABLE,
        "load_error": _SYNTHETIC_DATA_GENERATOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_synthetic_data_generator_available",
            "synthetic_data_generator_memory_add",
            "synthetic_data_generator_memory_search",
        ],
    }


__all__ = [
    "is_synthetic_data_generator_available",
    "synthetic_data_generator_memory_add",
    "synthetic_data_generator_memory_search",
    "synthetic_data_generator_get_info",
]

if _SYNTHETIC_DATA_GENERATOR_AVAILABLE:
    _logger.info("synthetic-data-generator adapter configured")
else:
    _logger.debug("synthetic-data-generator adapter not configured")
