"""OpenTelemetry integration for OKTIMAS.

Provides OpenTelemetry tracing/metrics/logging hooks for OKTIMAS agents, so
every agent step can be exported to any OTLP backend (Jaeger, Tempo, Honeycomb,
Datadog, Grafana, ...).

License: Apache 2.0 (compatible with OKTIMAS)
Original: https://github.com/open-telemetry/opentelemetry-specification
"""

from __future__ import annotations

import logging

# OpenTelemetry - only usable if the SDK is installed
_OPENTELEMETRY_AVAILABLE = False

try:
    from opentelemetry import trace as _otel_trace  # noqa: F401
    _OPENTELEMETRY_AVAILABLE = True
except Exception:
    _OPENTELEMETRY_AVAILABLE = False

_logger = logging.getLogger("oktimas.opentelemetry")

_SIGNALS = ["traces", "metrics", "logs", "baggage", "context"]


def is_opentelemetry_available() -> bool:
    """Check if the OpenTelemetry SDK is importable."""
    return _OPENTELEMETRY_AVAILABLE


def opentelemetry_get_info() -> dict:
    """Return OpenTelemetry integration info."""
    return {
        "name": "OpenTelemetry",
        "url": "https://github.com/open-telemetry/opentelemetry-specification",
        "license": "Apache-2.0",
        "available": _OPENTELEMETRY_AVAILABLE,
        "signals": list(_SIGNALS),
        "functions": [
            "is_opentelemetry_available",
            "opentelemetry_get_info",
            "opentelemetry_start_span",
            "opentelemetry_memory_add",
            "opentelemetry_memory_search",
        ],
    }


def opentelemetry_start_span(name: str = "oktimas.span", attributes: dict | None = None):
    """Start a tracing span. Returns the span, or None when OTel is missing."""
    if not _OPENTELEMETRY_AVAILABLE:
        return None
    try:
        tracer = _otel_trace.get_tracer("oktimas")
        span = tracer.start_span(str(name or "oktimas.span"))
        for key, value in (attributes or {}).items():
            span.set_attribute(str(key), value)
        return span
    except Exception as e:
        _logger.error("start_span(%s) failed: %s", name, e)
        return None


def opentelemetry_memory_add(text: str, namespace: str = "opentelemetry") -> str:
    """Store an observability note in the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opentelemetry_memory_search(query: str, namespace: str = "opentelemetry",
                                k: int = 3) -> list:
    """Search observability notes via the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_opentelemetry_available",
    "opentelemetry_get_info",
    "opentelemetry_start_span",
    "opentelemetry_memory_add",
    "opentelemetry_memory_search",
]

if _OPENTELEMETRY_AVAILABLE:
    _logger.info("OpenTelemetry integration loaded successfully")
else:
    _logger.debug("opentelemetry not installed - integration is no-op")