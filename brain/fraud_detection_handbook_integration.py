"""Fraud Detection Handbook integration for OKTIMAS.

Fraud Detection Handbook (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fraud-detection-handbook/fraud-detection-handbook

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FRAUD_DETECTION_HANDBOOK_URL',)
_FRAUD_DETECTION_HANDBOOK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FRAUD_DETECTION_HANDBOOK_ENDPOINT = _val
        break
_FRAUD_DETECTION_HANDBOOK_AVAILABLE = bool(_FRAUD_DETECTION_HANDBOOK_ENDPOINT)
_FRAUD_DETECTION_HANDBOOK_IMPORT_ERROR = None if _FRAUD_DETECTION_HANDBOOK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Fraud Detection Handbook adapter"
)


_logger = logging.getLogger("oktimas.fraud_detection_handbook")


def is_fraud_detection_handbook_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FRAUD_DETECTION_HANDBOOK_AVAILABLE


def fraud_detection_handbook_memory_add(text: str, namespace: str = "fraud_detection_handbook") -> str:
    """Store a note in the OKTIMAS memory layer under the Fraud Detection Handbook namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fraud_detection_handbook_memory_search(query: str, namespace: str = "fraud_detection_handbook", k: int = 3) -> list:
    """Search OKTIMAS memory for Fraud Detection Handbook notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fraud_detection_handbook_get_info() -> dict:
    """Return Fraud Detection Handbook integration info for discovery/registry."""
    return {
        "name": "Fraud Detection Handbook",
        "repo": "https://github.com/fraud-detection-handbook/fraud-detection-handbook",
        "license": "unverified",
        "kind": "adapter",
        "available": _FRAUD_DETECTION_HANDBOOK_AVAILABLE,
        "load_error": _FRAUD_DETECTION_HANDBOOK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fraud_detection_handbook_available",
            "fraud_detection_handbook_memory_add",
            "fraud_detection_handbook_memory_search",
        ],
    }


__all__ = [
    "is_fraud_detection_handbook_available",
    "fraud_detection_handbook_memory_add",
    "fraud_detection_handbook_memory_search",
    "fraud_detection_handbook_get_info",
]

if _FRAUD_DETECTION_HANDBOOK_AVAILABLE:
    _logger.info("Fraud Detection Handbook adapter configured")
else:
    _logger.debug("Fraud Detection Handbook adapter not configured")
