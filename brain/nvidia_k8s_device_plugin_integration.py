"""NVIDIA k8s Device Plugin integration for OKTIMAS.

NVIDIA k8s Device Plugin (unverified) [354] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NVIDIA/k8s-device-plugin

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NVIDIA_K8S_DEVICE_PLUGIN_URL',)
_NVIDIA_K8S_DEVICE_PLUGIN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NVIDIA_K8S_DEVICE_PLUGIN_ENDPOINT = _val
        break
_NVIDIA_K8S_DEVICE_PLUGIN_AVAILABLE = bool(_NVIDIA_K8S_DEVICE_PLUGIN_ENDPOINT)
_NVIDIA_K8S_DEVICE_PLUGIN_IMPORT_ERROR = None if _NVIDIA_K8S_DEVICE_PLUGIN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NVIDIA k8s Device Plugin adapter"
)


_logger = logging.getLogger("oktimas.nvidia_k8s_device_plugin")


def is_nvidia_k8s_device_plugin_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NVIDIA_K8S_DEVICE_PLUGIN_AVAILABLE


def nvidia_k8s_device_plugin_memory_add(text: str, namespace: str = "nvidia_k8s_device_plugin") -> str:
    """Store a note in the OKTIMAS memory layer under the NVIDIA k8s Device Plugin namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nvidia_k8s_device_plugin_memory_search(query: str, namespace: str = "nvidia_k8s_device_plugin", k: int = 3) -> list:
    """Search OKTIMAS memory for NVIDIA k8s Device Plugin notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nvidia_k8s_device_plugin_get_info() -> dict:
    """Return NVIDIA k8s Device Plugin integration info for discovery/registry."""
    return {
        "name": "NVIDIA k8s Device Plugin",
        "repo": "https://github.com/NVIDIA/k8s-device-plugin",
        "license": "unverified",
        "kind": "adapter",
        "available": _NVIDIA_K8S_DEVICE_PLUGIN_AVAILABLE,
        "load_error": _NVIDIA_K8S_DEVICE_PLUGIN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nvidia_k8s_device_plugin_available",
            "nvidia_k8s_device_plugin_memory_add",
            "nvidia_k8s_device_plugin_memory_search",
        ],
    }


__all__ = [
    "is_nvidia_k8s_device_plugin_available",
    "nvidia_k8s_device_plugin_memory_add",
    "nvidia_k8s_device_plugin_memory_search",
    "nvidia_k8s_device_plugin_get_info",
]

if _NVIDIA_K8S_DEVICE_PLUGIN_AVAILABLE:
    _logger.info("NVIDIA k8s Device Plugin adapter configured")
else:
    _logger.debug("NVIDIA k8s Device Plugin adapter not configured")
