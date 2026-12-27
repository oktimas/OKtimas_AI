"""Semantic Kernel integration for OKTIMAS.

Provides select Semantic Kernel capabilities integrated into the OKTIMAS framework.
Semantic Kernel is Microsoft's SDK for building AI agents with plugins and skills.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/microsoft/semantic-kernel
"""

from __future__ import annotations

import logging

# Semantic Kernel integration - only load if available
_SEMANTIC_KERNEL_AVAILABLE = False

try:
    import semantic_kernel
    _SEMANTIC_KERNEL_AVAILABLE = True
except Exception:
    _SEMANTIC_KERNEL_AVAILABLE = False

_logger = logging.getLogger("oktimas.semantic_kernel")


def is_semantic_kernel_available() -> bool:
    """Check if Semantic Kernel is available in the current environment."""
    return _SEMANTIC_KERNEL_AVAILABLE


def create_kernel(**plugins):
    """Create a Semantic Kernel kernel integrated with OKTIMAS."""
    if not _SEMANTIC_KERNEL_AVAILABLE:
        return None

    try:
        from semantic_kernel import Kernel

        kernel = Kernel()

        # Register plugins if provided
        for plugin_name, plugin_obj in plugins.items():
            if plugin_obj is not None:
                kernel.plugin_plugin_register(plugin_name, plugin_obj)

        return kernel
    except Exception as e:
        _logger.error(f"Error creating Semantic Kernel: {e}")
        return None


def semantic_kernel_memory_add(text: str, namespace: str = "semantic_kernel") -> str:
    """Add memory using Semantic Kernel format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def semantic_kernel_memory_search(query: str, namespace: str = "semantic_kernel",
                                  k: int = 3) -> list:
    """Search memory using Semantic Kernel query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def semantic_kernel_get_info() -> dict:
    """Return Semantic Kernel integration info for discovery/registry."""
    return {
        "name": "Semantic Kernel",
        "repo": "https://github.com/microsoft/semantic-kernel",
        "license": "MIT",
        "available": _SEMANTIC_KERNEL_AVAILABLE,
        "capabilities": [
            "is_semantic_kernel_available",
            "create_kernel",
            "semantic_kernel_memory_add",
            "semantic_kernel_memory_search",
        ],
    }


# Export key symbols for easy importing
__all__ = [
    "is_semantic_kernel_available",
    "create_kernel",
    "semantic_kernel_memory_add",
    "semantic_kernel_memory_search",
    "semantic_kernel_get_info",
]

# Log integration status
if _SEMANTIC_KERNEL_AVAILABLE:
    _logger.info("Semantic Kernel integration loaded successfully")
else:
    _logger.debug("Semantic Kernel not available - integration will be no-op")
