#!/usr/bin/env python
"""
MIT License - Copyright (c) 2026 Hassan Ali

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

#!/usr/bin/env python
"""
Observability v1.0 - Tracing, Metrics, Logging, Dashboards.

Professional implementation of an observability system that supports:
- Distributed tracing with span management
- Multi-type metrics collection (counters, gauges, histograms)
- Structured logging with correlation IDs
- Dashboard data generation
- Integration with all subsystems
"""

import json
import os
import time
import uuid
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from enum import Enum
from threading import Lock
from typing import Any, Dict, List, Optional, Tuple


class SpanStatus(Enum):
    """Enum representing span completion status."""
    RECORDED = "recorded"
    IN_PROGRESS = "in_progress"
    FAILED = "failed"
    COMPLETED = "completed"


class MetricType(Enum):
    """Enum representing metric types."""
    COUNTER = "counter"
    GAUGE = "gauge"
    HISTOGRAM = "histogram"
    SUMMARY = "summary"


@dataclass
class Span:
    """Represents a single trace span."""
    span_id: str
    parent_span_id: Optional[str] = None
    name: str = ""
    start_time: float = field(default_factory=time.time)
    end_time: Optional[float] = None
    status: SpanStatus = SpanStatus.IN_PROGRESS
    attributes: Dict[str, Any] = field(default_factory=dict)
    events: List[dict] = field(default_factory=list)
    links: List[str] = field(default_factory=list)


@dataclass
class MetricPoint:
    """Represents a single metric data point."""
    name: str
    metric_type: MetricType
    value: float
    labels: Dict[str, str] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)


@dataclass
class Trace:
    """Represents a complete trace with multiple spans."""
    trace_id: str
    spans: List[Span] = field(default_factory=list)
    status: SpanStatus = SpanStatus.RECORDED
    created_at: float = field(default_factory=time.time)


class Observability:
    """
    Professional Observability implementation supporting:
    - Distributed tracing with span management
    - Multi-type metrics collection (counters, gauges, histograms)
    - Structured logging with correlation IDs
    - Dashboard data generation
    - Integration with all subsystems
    """

    def __init__(self, max_traces: int = 1000, max_metrics: int = 10000):
        self.max_traces = max_traces
        self.max_metrics = max_metrics
        self.traces: Dict[str, Trace] = {}
        self.metrics: Dict[str, List[MetricPoint]] = defaultdict(list)
        self.span_locks: Dict[str, Lock] = defaultdict(Lock)
        self.correlation_id: Optional[str] = None
        self._lock = Lock()

    # --- Tracing ---

    def start_span(self, name: str, parent_span_id: Optional[str] = None) -> Span:
        """Start a new span for tracing."""
        span_id = str(uuid.uuid4())
        span = Span(
            span_id=span_id,
            parent_span_id=parent_span_id,
            name=name,
            start_time=time.time(),
            status=SpanStatus.IN_PROGRESS,
        )

        with self._lock:
            if self.correlation_id:
                if self.correlation_id not in self.traces:
                    self.traces[self.correlation_id] = Trace(
                        trace_id=self.correlation_id
                    )
                trace = self.traces[self.correlation_id]
                trace.spans.append(span)
            else:
                self.correlation_id = span_id
                self.traces[span_id] = Trace(trace_id=span_id, spans=[span])

        return span

    def end_span(self, span_id: str, status: SpanStatus = SpanStatus.COMPLETED) -> Optional[Span]:
        """End a span and record its final status."""
        with self._lock:
            span = None
            trace_id = None
            for tid, trace in self.traces.items():
                for s in trace.spans:
                    if s.span_id == span_id:
                        span = s
                        trace_id = tid
                        break
                if span:
                    break

            if span:
                span.end_time = time.time()
                span.status = status
                return span

        return None

    def add_span_attribute(self, span_id: str, key: str, value: Any) -> bool:
        """Add an attribute to a span."""
        with self._lock:
            span = self._find_span(span_id)
            if span:
                span.attributes[key] = value
                return True
        return False

    def _find_span(self, span_id: str) -> Optional[Span]:
        """Find a span by ID across all traces."""
        for trace in self.traces.values():
            for span in trace.spans:
                if span.span_id == span_id:
                    return span
        return None

    # --- Metrics ---

    def increment_counter(self, name: str, value: float = 1.0, labels: Dict[str, str] = None) -> None:
        """Increment a counter metric."""
        self._record_metric(name, MetricType.COUNTER, value, labels)

    def set_gauge(self, name: str, value: float, labels: Dict[str, str] = None) -> None:
        """Set a gauge metric."""
        self._record_metric(name, MetricType.GAUGE, value, labels)

    def record_histogram(self, name: str, value: float, labels: Dict[str, str] = None) -> None:
        """Record a histogram value."""
        self._record_metric(name, MetricType.HISTOGRAM, value, labels)

    def _record_metric(self, name: str, metric_type: MetricType, value: float, labels: Dict[str, str] = None) -> None:
        """Record a metric point."""
        labels = labels or {}
        point = MetricPoint(
            name=name,
            metric_type=metric_type,
            value=value,
            labels=labels,
            timestamp=time.time(),
        )

        with self._lock:
            metric_key = f"{name}:{str(labels) if labels else ''}"
            if metric_key in self.metrics:
                if len(self.metrics[metric_key]) >= self.max_metrics:
                    pass  # Limit reached
            self.metrics[metric_key].append(point)

    def get_metrics_summary(self, name: Optional[str] = None) -> Dict[str, Any]:
        """Get a summary of recorded metrics."""
        with self._lock:
            if name:
                metric_points = []
                for key, points in self.metrics.items():
                    if key.startswith(name + ":"):
                        metric_points.extend(points)
                return {
                    "metric_name": name,
                    "count": len(metric_points),
                    "points": [asdict(p) for p in metric_points[-50:]],
                }
            else:
                summary = {}
                for key, points in self.metrics.items():
                    metric_name = key.split(":")[0] if ":" in key else key
                    if metric_name not in summary:
                        summary[metric_name] = {
                            "count": len(points),
                            "values": [p.value for p in points],
                        }
                    else:
                        summary[metric_name]["count"] += len(points)
                        summary[metric_name]["values"].extend([p.value for p in points])
                return summary

    # --- Structured Logging ---

    def set_correlation_id(self, correlation_id: str) -> None:
        """Set the correlation ID for the current context."""
        with self._lock:
            self.correlation_id = correlation_id

    def log_structured(self, level: str, message: str, context: Dict[str, Any] = None) -> None:
        """Log a structured message with correlation ID."""
        log_entry = {
            "timestamp": time.time(),
            "level": level,
            "message": message,
            "correlation_id": self.correlation_id or "none",
            "context": context or {},
        }
        self._json_log(log_entry)

    def _json_log(self, entry: dict) -> None:
        """Output a JSON log entry."""
        print(json.dumps(entry))

    # --- Dashboard Data ---

    def get_dashboard_data(self) -> Dict[str, Any]:
        """Generate dashboard data with current observability state."""
        with self._lock:
            total_traces = len(self.traces)
            total_spans = sum(len(t.spans) for t in self.traces.values())

            metric_counts = {}
            for key, points in self.metrics.items():
                metric_name = key.split(":")[0] if ":" in key else key
                metric_counts[metric_name] = len(points)

            status_counts = defaultdict(int)
            for trace in self.traces.values():
                for span in trace.spans:
                    status_counts[span.status.value] += 1

            return {
                "correlation_id": self.correlation_id or "none",
                "total_traces": total_traces,
                "total_spans": total_spans,
                "status_breakdown": dict(status_counts),
                "metric_summary": {
                    metric_name: count
                    for metric_name, count in metric_counts.items()
                },
                "active_traces": list(self.traces.keys())[-10:],
                "timestamp": time.time(),
            }

    # --- Subsystem Integration ---

    def trace_tool_call(self, tool_name: str, tool_args: dict, tool_result: Any = None) -> dict:
        """Trace a tool call with full span tracking."""
        span = self.start_span("tool_call:" + tool_name)
        self.add_span_attribute(span.span_id, "tool_name", tool_name)
        self.add_span_attribute(span.span_id, "tool_args", str(tool_args) if tool_args else "none")
        self.increment_counter("tool_calls_total")
        self.increment_counter("tool_calls:" + tool_name)
        return {
            "span_id": span.span_id,
            "correlation_id": self.correlation_id,
        }

    def trace_tool_result(self, span_context: dict, result: Any, success: bool = True) -> None:
        """Trace a tool result and end the span."""
        span_id = span_context.get("span_id")
        if span_id:
            self.add_span_attribute(span_id, "tool_result", str(result) if result else "none")
            if success:
                self.increment_counter("tool_calls_successful")
            else:
                self.increment_counter("tool_calls_failed")
            self.end_span(span_id, SpanStatus.COMPLETED if success else SpanStatus.FAILED)

    def trace_plan_execution(self, plan_id: str, step_name: str, success: bool = True) -> None:
        """Trace plan execution steps."""
        self.start_span("plan_step:" + step_name)
        self.increment_counter("plan_steps_total")
        if success:
            self.increment_counter("plan_steps_successful")
        else:
            self.increment_counter("plan_steps_failed")

    def trace_reflection(self, reflection_id: str, round_num: int, success: bool = True) -> None:
        """Trace reflection rounds."""
        self.start_span("reflection_round:" + str(round_num))
        self.increment_counter("reflection_rounds_total")
        if success:
            self.increment_counter("reflection_rounds_successful")
        else:
            self.increment_counter("reflection_rounds_failed")

    # --- Utility Methods ---

    def get_trace(self, trace_id: str) -> Optional[Trace]:
        """Get a trace by ID."""
        return self.traces.get(trace_id)

    def clear_old_traces(self, max_age_seconds: int = 3600) -> int:
        """Clear traces older than specified age."""
        current_time = time.time()
        cleared = 0

        with self._lock:
            to_remove = []
            for trace_id, trace in self.traces.items():
                if current_time - trace.created_at > max_age_seconds:
                    to_remove.append(trace_id)
                    cleared += 1

            for trace_id in to_remove:
                del self.traces[trace_id]

        if cleared > 0:
            pass  # self._log("Cleared " + str(cleared) + " old traces")

        return cleared

    def _log(self, message: str, source: str = "observability"):
        """Internal logging method."""
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        print("[%s] [%s] %s" % (timestamp, source, message))


# Test/demo mode
if __name__ == "__main__":
    print("=== Observability Test ===")

    obs = Observability(max_traces=100, max_metrics=500)

    obs.set_correlation_id("corr-12345")

    print("1. Tracing tool calls...")
    ctx1 = obs.trace_tool_call("pyomo", {"operation": "optimize", "model": "test"})
    print("   Started span: " + ctx1["span_id"])

    ctx2 = obs.trace_tool_call("dwsim", {"simulation": "energy", "duration": 30})
    print("   Started span: " + ctx2["span_id"])

    print("2. Recording metrics...")
    obs.increment_counter("user_actions_total")
    obs.set_gauge("memory_usage_mb", 512.5)
    obs.record_histogram("response_time_ms", 150.0)
    obs.increment_counter("user_actions_total")
    print("   Metrics recorded")

    print("3. Generating dashboard data...")
    dashboard = obs.get_dashboard_data()
    print("   Correlation ID: " + dashboard["correlation_id"])
    print("   Total traces: " + str(dashboard["total_traces"]))
    print("   Total spans: " + str(dashboard["total_spans"]))
    print("   Status breakdown: " + str(dashboard["status_breakdown"]))
    print("   Metric summary: " + str(dashboard["metric_summary"]))

    print("4. Getting metrics summary...")
    metrics = obs.get_metrics_summary()
    print("   Metrics keys: " + str(list(metrics.keys()))[:5])

    print("5. Clearing old traces...")
    cleared = obs.clear_old_traces(max_age_seconds=60)
    print("   Cleared " + str(cleared) + " old traces")

    print("=== Observability Test Complete ===")