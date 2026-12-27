#!/usr/bin/env python
"""Desktop Safety v1.0 - Desktop Monitoring and Safety Gates."""

from dataclasses import dataclass, field
import json
import os
import time
import uuid
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple


class SafetyStatus(Enum):
    """Enum representing safety evaluation status."""
    SAFE = "safe"
    REVIEW = "review"
    BLOCK = "block"
    ALERT = "alert"


class ActionType(Enum):
    """Enum representing types of desktop actions."""
    MOUSE_CLICK = "mouse_click"
    KEYBOARD_INPUT = "keyboard_input"
    APP_LAUNCH = "app_launch"
    FILE_OPERATION = "file_operation"
    SYSTEM_COMMAND = "system_command"
    COPY_PASTE = "copy_paste"
    WINDOW_SWITCH = "window_switch"


@dataclass
class SafetyEvent:
    """Represents a safety-evaluated desktop event."""
    event_id: str
    action_type: ActionType
    timestamp: float
    source: str
    content: str
    safety_status: SafetyStatus
    reasons: List[str] = field(default_factory=list)
    severity: str = "low"
    requires_human_approval: bool = False
    blocked_at: Optional[float] = None


@dataclass
class SafetyProfile:
    """Represents user-specific safety preferences."""
    user_id: str
    allow_app_launch: bool = True
    allow_file_operations: bool = True
    allow_system_commands: bool = False
    allow_copy_paste: bool = True
    critical_actions_require_approval: bool = True
    monitored_apps: Set[str] = field(default_factory=set)
    blocked_apps: Set[str] = field(default_factory=set)
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)


class DesktopSafety:
    """
    Professional Desktop Safety implementation supporting:
    - Screen content monitoring with safety evaluation
    - Dangerous action detection and prevention
    - Human-in-loop protocols for critical actions
    - Integration with guardrails v2 and observability
    - Application and process safety tracking
    """

    def __init__(self, profile: Optional[SafetyProfile] = None):
        self.profile = profile or SafetyProfile(user_id="default")
        self.monitored_events: List[SafetyEvent] = []
        self.guardrails = None
        self.observability = None

    def set_guardrails(self, guardrails):
        self.guardrails = guardrails

    def set_observability(self, observability):
        self.observability = observability

    def evaluate_action(self, action: dict):
        """Evaluate a desktop action for safety."""
        event_id = str(uuid.uuid4())
        timestamp = time.time()

        action_type = ActionType(action.get("action_type", "mouse_click"))
        source = action.get("source", "unknown")
        content = action.get("content", "")

        reasons = []
        safety_status = SafetyStatus.SAFE
        requires_approval = False

        # Check blocked applications
        if source in self.profile.blocked_apps:
            reasons.append("Action from blocked application: " + source)
            safety_status = SafetyStatus.BLOCK

        # Check critical actions requiring approval
        if self.profile.critical_actions_require_approval:
            if action_type in (ActionType.SYSTEM_COMMAND, ActionType.FILE_OPERATION):
                requires_approval = True
                reasons.append("Critical action requires human approval")
                safety_status = SafetyStatus.REVIEW

        # Check PII/PHI using guardrails
        if self.guardrails:
            from tools.guardrails_v2 import GuardrailsV2
            pii_result = self.guardrails.detect_and_redact_pii(content)
            if pii_result.detected:
                reasons.append("PII detected")
                if safety_status != SafetyStatus.BLOCK:
                    safety_status = SafetyStatus.REVIEW

            phi_result = self.guardrails.detect_and_redact_phi(content)
            if phi_result.detected:
                reasons.append("PHI detected")
                if safety_status != SafetyStatus.BLOCK:
                    safety_status = SafetyStatus.REVIEW

        # Check dangerous content using guardrails gate
        if self.guardrails:
            gate_result = self.guardrails.evaluate_dangerous_gate(content)
            if gate_result.status == SafetyStatus.BLOCK:
                reasons.append("Dangerous content detected")
                safety_status = SafetyStatus.BLOCK
            elif gate_result.status == SafetyStatus.ALERT:
                if safety_status != SafetyStatus.BLOCK:
                    safety_status = SafetyStatus.REVIEW
                    reasons.append("Warning: " + gate_result.severity + " content")

        # Final status
        blocked = safety_status == SafetyStatus.BLOCK
        blocked_at = timestamp if blocked else None

        event = SafetyEvent(
            event_id=event_id,
            action_type=action_type,
            timestamp=timestamp,
            source=source,
            content=content,
            safety_status=safety_status,
            reasons=reasons,
            severity="high" if safety_status == SafetyStatus.BLOCK else ("medium" if safety_status == SafetyStatus.REVIEW else "low"),
            requires_human_approval=requires_approval,
            blocked_at=blocked_at,
        )

        self.monitored_events.append(event)
        if len(self.monitored_events) > 1000:
            self.monitored_events = self.monitored_events[-500:]

        # Record observability
        if self.observability:
            self.observability.increment_counter("desktop_safety_events_total")
            if safety_status == SafetyStatus.BLOCK:
                self.observability.increment_counter("desktop_safety_blocks")
            if requires_approval:
                self.observability.increment_counter("desktop_safety_approvals")

        return event

    def block_application(self, app_name: str):
        """Add application to blocked list."""
        self.profile.blocked_apps.add(app_name)
        self.profile.updated_at = time.time()

    def allow_application(self, app_name: str):
        """Remove application from blocked list."""
        self.profile.blocked_apps.discard(app_name)
        self.profile.updated_at = time.time()

    def set_profile(self, profile: SafetyProfile):
        """Set user safety profile."""
        self.profile = profile

    def get_profile(self) -> SafetyProfile:
        """Get current safety profile."""
        return self.profile

    def get_event_stats(self) -> dict:
        """Get event statistics."""
        total = len(self.monitored_events)
        if total == 0:
            return {"total": 0, "blocks": 0, "reviews": 0, "safe": 0, "block_rate": 0.0}

        blocks = sum(1 for e in self.monitored_events if e.safety_status == SafetyStatus.BLOCK)
        reviews = sum(1 for e in self.monitored_events if e.safety_status == SafetyStatus.REVIEW)
        safe = sum(1 for e in self.monitored_events if e.safety_status == SafetyStatus.SAFE)

        return {
            "total": total,
            "blocks": blocks,
            "reviews": reviews,
            "safe": safe,
            "block_rate": round(blocks / total * 100, 2) if total > 0 else 0.0,
        }

    def _log(self, message: str, source: str = "desktop_safety"):
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        print("[%s] [%s] %s" % (timestamp, source, message))


if __name__ == "__main__":
    print("=== Desktop Safety Test ===")

    safety = DesktopSafety()
    safety.block_application("calc.exe")

    safe_action = {"action_type": "mouse_click", "source": "notepad.exe", "content": "Opening a text document"}
    event = safety.evaluate_action(safe_action)
    print("Safe action: " + event.safety_status.value)

    dangerous = {"action_type": "system_command", "source": "unknown", "content": "del C:\\windows\\system32"}
    event2 = safety.evaluate_action(dangerous)
    print("Dangerous action: " + event2.safety_status.value)
    print("Reasons: " + ", ".join(event2.reasons))

    pii_action = {"action_type": "keyboard_input", "source": "browser", "content": "john.doe@example.com"}
    event3 = safety.evaluate_action(pii_action)
    print("PII action: " + event3.safety_status.value)
    print("PII: " + str(event3.reasons))

    stats = safety.get_event_stats()
    print("Stats: " + str(stats))

    print("=== Desktop Safety Test Complete ===")