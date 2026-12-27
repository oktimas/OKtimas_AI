"""mitre-attack/attack-cti integration for OKTIMAS.

mitre-attack/attack-cti (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mitre-attack/attack-cti

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MITRE_ATTACK_ATTACK_CTI_URL',)
_MITRE_ATTACK_ATTACK_CTI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MITRE_ATTACK_ATTACK_CTI_ENDPOINT = _val
        break
_MITRE_ATTACK_ATTACK_CTI_AVAILABLE = bool(_MITRE_ATTACK_ATTACK_CTI_ENDPOINT)
_MITRE_ATTACK_ATTACK_CTI_IMPORT_ERROR = None if _MITRE_ATTACK_ATTACK_CTI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mitre-attack/attack-cti adapter"
)


_logger = logging.getLogger("oktimas.mitre_attack_attack_cti")


def is_mitre_attack_attack_cti_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MITRE_ATTACK_ATTACK_CTI_AVAILABLE


def mitre_attack_attack_cti_memory_add(text: str, namespace: str = "mitre_attack_attack_cti") -> str:
    """Store a note in the OKTIMAS memory layer under the mitre-attack/attack-cti namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mitre_attack_attack_cti_memory_search(query: str, namespace: str = "mitre_attack_attack_cti", k: int = 3) -> list:
    """Search OKTIMAS memory for mitre-attack/attack-cti notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mitre_attack_attack_cti_get_info() -> dict:
    """Return mitre-attack/attack-cti integration info for discovery/registry."""
    return {
        "name": "mitre-attack/attack-cti",
        "repo": "https://github.com/mitre-attack/attack-cti",
        "license": "unverified",
        "kind": "adapter",
        "available": _MITRE_ATTACK_ATTACK_CTI_AVAILABLE,
        "load_error": _MITRE_ATTACK_ATTACK_CTI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mitre_attack_attack_cti_available",
            "mitre_attack_attack_cti_memory_add",
            "mitre_attack_attack_cti_memory_search",
        ],
    }


__all__ = [
    "is_mitre_attack_attack_cti_available",
    "mitre_attack_attack_cti_memory_add",
    "mitre_attack_attack_cti_memory_search",
    "mitre_attack_attack_cti_get_info",
]

if _MITRE_ATTACK_ATTACK_CTI_AVAILABLE:
    _logger.info("mitre-attack/attack-cti adapter configured")
else:
    _logger.debug("mitre-attack/attack-cti adapter not configured")
