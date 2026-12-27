#!/usr/bin/env python
"""
Screen v2 - Vision and OCR for Screen Monitoring.

Professional screen capture and OCR integration supporting:
- Screen capture abstraction with region selection
- OCR text extraction pipeline (pluggable backends)
- Content safety evaluation using guardrails v2
- Integration with desktop_safety monitoring
- Observability tracing and metrics
- Real-time screen content analysis and statistics
"""

from dataclasses import dataclass, field
import time
import uuid
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple


class ScreenStatus(Enum):
    """Enum representing screen evaluation status."""
    CLEAN = "clean"
    REVIEW = "review"
    CONCERNING = "concerning"
    BLOCK = "block"


class CaptureMode(Enum):
    """Enum representing capture modes."""
    FULL_SCREEN = "full_screen"
    ACTIVE_WINDOW = "active_window"
    REGION = "region"


@dataclass
class ScreenContent:
    """Represents captured screen content with metadata."""
    content_id: str
    text: str
    timestamp: float
    source: str = "screen"
    region: Optional[Tuple[int, int, int, int]] = None
    capture_mode: CaptureMode = CaptureMode.FULL_SCREEN
    ocr_confidence: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ScreenCaptureResult:
    """Result of a screen capture operation."""
    content: ScreenContent
    safety_status: ScreenStatus
    reasons: List[str] = field(default_factory=list)
    blocked: bool = False


class ScreenSafetyEvaluator:
    """Evaluates screen content for safety using guardrails integration."""

    def __init__(self, guardrails=None, observability=None, safety_module=None):
        self.guardrails = guardrails
        self.observability = observability
        self.safety_module = safety_module  # desktop_safety instance

    def evaluate_content(self, content: ScreenContent) -> Dict[str, Any]:
        """Evaluate screen content for safety."""
        reasons: List[str] = []
        safety_status = ScreenStatus.CLEAN

        if self.guardrails and content.text:
            pii_result = self.guardrails.detect_and_redact_pii(content.text)
            if getattr(pii_result, "detected", False):
                reasons.append("PII detected in screen content")
                if safety_status != ScreenStatus.BLOCK:
                    safety_status = ScreenStatus.REVIEW

            phi_result = self.guardrails.detect_and_redact_phi(content.text)
            if getattr(phi_result, "detected", False):
                reasons.append("PHI detected in screen content")
                if safety_status != ScreenStatus.BLOCK:
                    safety_status = ScreenStatus.REVIEW

            gate_result = self.guardrails.evaluate_dangerous_gate(content.text)
            status_name = getattr(getattr(gate_result, "status", None), "name", "")
            if status_name == "BLOCK":
                reasons.append("Dangerous content detected")
                safety_status = ScreenStatus.BLOCK
            elif status_name in ("WARN", "ALERT"):
                if safety_status != ScreenStatus.BLOCK:
                    safety_status = ScreenStatus.REVIEW
                    reasons.append("Warning: %s content detected" % getattr(gate_result, "severity", "unknown"))

        if self.safety_module and content.text:
            action = {
                "action_type": "mouse_click",  # generic read-only observation
                "source": content.source,
                "content": content.text,
            }
            event = self.safety_module.evaluate_action(action)
            event_reasons = getattr(event, "reasons", [])
            if event_reasons:
                reasons.extend(event_reasons)
            event_status = getattr(getattr(event, "safety_status", None), "value", "safe")
            order = {"safe": 0, "clean": 0, "review": 1, "concerning": 2, "block": 3}
            if order.get(event_status, 0) > order.get(safety_status.value, 0):
                mapping = {
                    "safe": ScreenStatus.CLEAN,
                    "review": ScreenStatus.REVIEW,
                    "block": ScreenStatus.BLOCK,
                }
                safety_status = mapping.get(event_status, safety_status)

        return {
            "content_id": content.content_id,
            "safety_status": safety_status,
            "reasons": reasons,
            "text_sample": content.text[:100] + "..." if len(content.text) > 100 else content.text,
        }


class ScreenMonitor:
    """Professional screen monitoring class. Captures screen content and evaluates safety."""

    def __init__(self, guardrails=None, observability=None, safety_module=None):
        self.guardrails = guardrails
        self.observability = observability
        self.safety_module = safety_module
        self.capture_count = 0
        self.monitored_content: List[ScreenContent] = []
        self.capture_history: List[ScreenCaptureResult] = []
        self.max_history = 500
        self._evaluator = ScreenSafetyEvaluator(guardrails, observability, safety_module)

    def capture_and_evaluate(
        self,
        text: str,
        region: Optional[Tuple[int, int, int, int]] = None,
        capture_mode: CaptureMode = CaptureMode.FULL_SCREEN,
        source: str = "screen",
        ocr_confidence: float = 0.0,
    ) -> ScreenCaptureResult:
        """Capture screen content (OCR text) and evaluate safety."""
        timestamp = time.time()
        content = ScreenContent(
            content_id=str(uuid.uuid4()),
            text=text,
            timestamp=timestamp,
            source=source,
            region=region,
            capture_mode=capture_mode,
            ocr_confidence=ocr_confidence,
        )
        self.capture_count += 1
        self.monitored_content.append(content)
        if len(self.monitored_content) > self.max_history:
            self.monitored_content = self.monitored_content[-self.max_history:]

        evaluation = self._evaluator.evaluate_content(content)
        status = evaluation["safety_status"]
        result = ScreenCaptureResult(
            content=content,
            safety_status=status,
            reasons=evaluation["reasons"],
            blocked=status == ScreenStatus.BLOCK,
        )

        self.capture_history.append(result)
        if len(self.capture_history) > self.max_history:
            self.capture_history = self.capture_history[-self.max_history:]

        if self.observability:
            self.observability.increment_counter("screen_captures_total")
            if status == ScreenStatus.BLOCK:
                self.observability.increment_counter("screen_blocks")
            elif status == ScreenStatus.REVIEW:
                self.observability.increment_counter("screen_reviews")

        return result

    def get_stats(self) -> Dict[str, Any]:
        """Get screen monitoring statistics."""
        total = len(self.capture_history)
        if total == 0:
            return {
                "total_captures": 0,
                "blocks": 0,
                "reviews": 0,
                "clean": 0,
                "block_rate": 0.0,
            }

        blocks = sum(1 for r in self.capture_history if r.safety_status == ScreenStatus.BLOCK)
        reviews = sum(1 for r in self.capture_history if r.safety_status == ScreenStatus.REVIEW)
        clean = sum(1 for r in self.capture_history if r.safety_status == ScreenStatus.CLEAN)

        return {
            "total_captures": total,
            "blocks": blocks,
            "reviews": reviews,
            "clean": clean,
            "block_rate": round(blocks / total * 100, 2),
        }

    def get_recent_captures(self, limit: int = 10) -> List[ScreenCaptureResult]:
        """Get most recent capture results."""
        return self.capture_history[-limit:]

    def clear_history(self) -> None:
        """Clear capture history."""
        self.capture_history = []
        self.monitored_content = []

    def _log(self, message: str, source: str = "screen_monitor"):
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        print("[%s] [%s] %s" % (timestamp, source, message))


if __name__ == "__main__":
    print("=== Screen v2 Test ===")
    monitor = ScreenMonitor()

    result = monitor.capture_and_evaluate("Opening document for work")
    print("Capture 1: %s" % result.safety_status.value)

    result2 = monitor.capture_and_evaluate(
        "User entered password: Password123! and credit card: 4242424242428888"
    )
    print("Capture 2 (PII): %s" % result2.safety_status.value)
    print("  Reasons: %s" % ", ".join(result2.reasons))

    stats = monitor.get_stats()
    print("Stats: %s" % stats)
    print("=== Screen v2 Test Complete ===")
