"""100-Days-Of-ML-Code integration for OKTIMAS.

100-Days-Of-ML-Code (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/MLEveryday/100-Days-Of-ML-Code

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MLEVERYDAY_100_DAYS_OF_ML_CODE_URL',)
_MLEVERYDAY_100_DAYS_OF_ML_CODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MLEVERYDAY_100_DAYS_OF_ML_CODE_ENDPOINT = _val
        break
_MLEVERYDAY_100_DAYS_OF_ML_CODE_AVAILABLE = bool(_MLEVERYDAY_100_DAYS_OF_ML_CODE_ENDPOINT)
_MLEVERYDAY_100_DAYS_OF_ML_CODE_IMPORT_ERROR = None if _MLEVERYDAY_100_DAYS_OF_ML_CODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the 100-Days-Of-ML-Code adapter"
)


_logger = logging.getLogger("oktimas.mleveryday_100_days_of_ml_code")


def is_mleveryday_100_days_of_ml_code_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MLEVERYDAY_100_DAYS_OF_ML_CODE_AVAILABLE


def mleveryday_100_days_of_ml_code_memory_add(text: str, namespace: str = "mleveryday_100_days_of_ml_code") -> str:
    """Store a note in the OKTIMAS memory layer under the 100-Days-Of-ML-Code namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mleveryday_100_days_of_ml_code_memory_search(query: str, namespace: str = "mleveryday_100_days_of_ml_code", k: int = 3) -> list:
    """Search OKTIMAS memory for 100-Days-Of-ML-Code notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mleveryday_100_days_of_ml_code_get_info() -> dict:
    """Return 100-Days-Of-ML-Code integration info for discovery/registry."""
    return {
        "name": "100-Days-Of-ML-Code",
        "repo": "https://github.com/MLEveryday/100-Days-Of-ML-Code",
        "license": "unverified",
        "kind": "adapter",
        "available": _MLEVERYDAY_100_DAYS_OF_ML_CODE_AVAILABLE,
        "load_error": _MLEVERYDAY_100_DAYS_OF_ML_CODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mleveryday_100_days_of_ml_code_available",
            "mleveryday_100_days_of_ml_code_memory_add",
            "mleveryday_100_days_of_ml_code_memory_search",
        ],
    }


__all__ = [
    "is_mleveryday_100_days_of_ml_code_available",
    "mleveryday_100_days_of_ml_code_memory_add",
    "mleveryday_100_days_of_ml_code_memory_search",
    "mleveryday_100_days_of_ml_code_get_info",
]

if _MLEVERYDAY_100_DAYS_OF_ML_CODE_AVAILABLE:
    _logger.info("100-Days-Of-ML-Code adapter configured")
else:
    _logger.debug("100-Days-Of-ML-Code adapter not configured")
