"""safelabs-eval integration for OKTIMAS.

safelabs-eval (Apache-2.0) [56] — optional Python package bridge with OKTIMAS memory.
https://github.com/AgentSafeLabs/safelabs-eval

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SAFELABS_EVAL_I_AVAILABLE = False
_SAFELABS_EVAL_I_IMPORT_ERROR = None
try:
    import safelabs_eval  # type: ignore
    _SAFELABS_EVAL_I_AVAILABLE = True
    _SAFELABS_EVAL_I_IMPORT_ERROR = None
except BaseException as exc:
    _SAFELABS_EVAL_I_AVAILABLE = False
    _SAFELABS_EVAL_I_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.safelabs_eval_i")
_ENV_REQUIRED = ('SAFELABS_EVAL_I_URL',)


def is_safelabs_eval_i_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SAFELABS_EVAL_I_AVAILABLE


def safelabs_eval_i_memory_add(text: str, namespace: str = "safelabs_eval_i") -> str:
    """Store a note in the OKTIMAS memory layer under the safelabs-eval namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def safelabs_eval_i_memory_search(query: str, namespace: str = "safelabs_eval_i", k: int = 3) -> list:
    """Search OKTIMAS memory for safelabs-eval notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def safelabs_eval_i_get_info() -> dict:
    """Return safelabs-eval integration info for discovery/registry."""
    info = {
        "name": "safelabs-eval",
        "repo": "https://github.com/AgentSafeLabs/safelabs-eval",
        "license": "Apache-2.0",
        "package": "safelabs-eval",
        "available": _SAFELABS_EVAL_I_AVAILABLE,
        "load_error": _SAFELABS_EVAL_I_IMPORT_ERROR,
        "capabilities": [
            "is_safelabs_eval_i_available",
            "safelabs_eval_i_memory_add",
            "safelabs_eval_i_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_safelabs_eval_i_available",
    "safelabs_eval_i_memory_add",
    "safelabs_eval_i_memory_search",
    "safelabs_eval_i_get_info",
]

if _SAFELABS_EVAL_I_AVAILABLE:
    _logger.info("safelabs-eval integration loaded")
else:
    _logger.debug("safelabs-eval not available - no-op bridge")
