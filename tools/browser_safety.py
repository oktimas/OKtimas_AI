#!/usr/bin/env python
"""
Browser Safety v1.0 - Browser Monitoring and Safety Gates.

Professional browser safety implementation supporting:
- URL filtering and safety evaluation
- Dangerous content detection in web pages
- PII/PHI redaction for browser content
- Integration with guardrails v2 and desktop_safety
- Browser session security tracking
"""

import time
import uuid
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple


class BrowserSafetyStatus(Enum):
    """Enum representing browser safety evaluation status."""
    SAFE = "safe"
    REVIEW = "review"
    BLOCK = "block"
    ALERT = "alert"


class BrowserAction(Enum):
    """Enum representing types of browser actions."""
    NAVIGATE = "navigate"
    CLICK = "click"
    FORM_SUBMIT = "form_submit"
    TEXT_INPUT = "text_input"
    POPUP = "popup"
    DOWNLOAD = "download"
    JAVASCRIPT = "javascript"


from dataclasses import dataclass, field


@dataclass
class BrowserSafetyEvent:
    """Represents a browser safety-evaluated event."""
    event_id: str
    action_type: BrowserAction
    timestamp: float
    url: str
    content: str  # form text, input content, etc.
    safety_status: BrowserSafetyStatus
    reasons: List[str] = field(default_factory=list)
    severity: str = "low"
    requires_human_approval: bool = False
    blocked_at: Optional[float] = None


@dataclass
class BrowserSafetyProfile:
    """Represents user-specific browser safety preferences."""
    user_id: str
    blocked_urls: List[str] = field(default_factory=list)
    allowed_domains: List[str] = field(default_factory=list)
    require_approval_for_forms: bool = True
    monitor_downloads: bool = True
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)


class BrowserSafety:
    """Professional Browser Safety implementation supporting:
    - URL filtering and safety evaluation
    - Dangerous content detection in web pages
    - PII/PHI redaction for browser content
    - Integration with guardrails v2 and desktop_safety
    - Browser session security tracking
    """

    def __init__(self, profile: Optional[BrowserSafetyProfile] = None):
        self.profile = profile or BrowserSafetyProfile(user_id="default")
        self.safety_event_id_counter = 0
        self.monitored_events: List[BrowserSafetyEvent] = []
        self.guardrails = None  # Will be set externally
        self.observability = None  # Will be set externally

    def set_guardrails(self, guardrails):
        """Set guardrails integration."""
        self.guardrails = guardrails

    def set_observability(self, observability):
        """Set observability integration."""
        self.observability = observability

    def evaluate_action(self, action: dict):
        """Evaluate a browser action for safety.
        Returns a BrowserSafetyEvent with status and reasons.
        """
        event_id = str(uuid.uuid4())
        timestamp = time.time()

        action_type = BrowserAction(action.get("action_type", "navigate"))
        url = action.get("url", "about:blank")
        content = action.get("content", "")

        reasons = []
        safety_status = BrowserSafetyStatus.SAFE
        requires_approval = False
        blocked = False

        # Check against blocked URLs
        if url in self.profile.blocked_urls:
            reasons.append("Action from blocked URL: " + url)
            safety_status = BrowserSafetyStatus.BLOCK

        # Check URL patterns for dangerous domains
        dangerous_patterns = ["phishing", "malware", "scam", "fake"]
        for pattern in dangerous_patterns:
            if pattern in url.lower():
                reasons.append("Dangerous URL pattern detected: " + pattern)
                if safety_status != BrowserSafetyStatus.BLOCK:
                    safety_status = BrowserSafetyStatus.REVIEW
                break

        # Check critical actions requiring approval
        if self.profile.require_approval_for_forms:
            if action_type in (BrowserAction.FORM_SUBMIT, BrowserAction.TEXT_INPUT):
                requires_approval = True
                reasons.append("Form submission or text input requires human approval")
                if safety_status != BrowserSafetyStatus.BLOCK:
                    safety_status = BrowserSafetyStatus.REVIEW

        # Check content for PII/PHI using guardrails
        if self.guardrails and content:
            from tools.guardrails_v2 import GuardrailsV2
            pii_result = self.guardrails.detect_and_redact_pii(content)
            if pii_result.detected:
                reasons.append("PII detected in browser content")
                if safety_status != BrowserSafetyStatus.BLOCK:
                    safety_status = BrowserSafetyStatus.REVIEW

            phi_result = self.guardrails.detect_and_redact_phi(content)
            if phi_result.detected:
                reasons.append("PHI detected in browser content")
                if safety_status != BrowserSafetyStatus.BLOCK:
                    safety_status = BrowserSafetyStatus.REVIEW

        # Check for dangerous content using guardrails gate
        if self.guardrails:
            gate_result = self.guardrails.evaluate_dangerous_gate(content)
            if gate_result.status == BrowserSafetyStatus.BLOCK:
                reasons.append("Dangerous content detected")
                safety_status = BrowserSafetyStatus.BLOCK
            elif gate_result.status == BrowserSafetyStatus.ALERT:
                if safety_status != BrowserSafetyStatus.BLOCK:
                    safety_status = BrowserSafetyStatus.REVIEW
                    reasons.append("Warning: " + gate_result.severity + " content detected")

        # Determine final status
        if safety_status == BrowserSafetyStatus.BLOCK:
            blocked = True
            blocked_at = timestamp
        else:
            blocked = False
            blocked_at = None

        event = BrowserSafetyEvent(
            event_id=event_id,
            action_type=action_type,
            timestamp=timestamp,
            url=url,
            content=content,
            safety_status=safety_status,
            reasons=reasons,
            severity="high" if safety_status == BrowserSafetyStatus.BLOCK else ("medium" if safety_status == BrowserSafetyStatus.REVIEW else "low"),
            requires_human_approval=requires_approval,
            blocked_at=blocked_at,
        )

        # Log the event
        self.monitored_events.append(event)
        if len(self.monitored_events) > 1000:
            self.monitored_events = self.monitored_events[-500:]  # Keep last 500

        # Record observability if available
        if self.observability:
            self.observability.increment_counter("browser_safety_events_total")
            if safety_status == BrowserSafetyStatus.BLOCK:
                self.observability.increment_counter("browser_safety_blocks")
            if requires_approval:
                self.observability.increment_counter("browser_safety_approvals")

        return event

    def block_url(self, url: str):
        """Add a URL to the blocked list."""
        self.profile.blocked_urls.append(url)
        self.profile.updated_at = time.time()

    def allow_url(self, url: str):
        """Remove a URL from the blocked list."""
        if url in self.profile.blocked_urls:
            self.profile.blocked_urls.remove(url)
        self.profile.updated_at = time.time()

    def set_profile(self, profile: BrowserSafetyProfile):
        """Set the user browser safety profile."""
        self.profile = profile

    def get_profile(self) -> BrowserSafetyProfile:
        """Get the current browser safety profile."""
        return self.profile

    def get_event_stats(self) -> dict:
        """Get statistics on monitored events."""
        total = len(self.monitored_events)
        if total == 0:
            return {"total": 0, "blocks": 0, "reviews": 0, "safe": 0, "block_rate": 0.0}

        blocks = sum(1 for e in self.monitored_events if e.safety_status == BrowserSafetyStatus.BLOCK)
        reviews = sum(1 for e in self.monitored_events if e.safety_status == BrowserSafetyStatus.REVIEW)
        safe = sum(1 for e in self.monitored_events if e.safety_status == BrowserSafetyStatus.SAFE)

        return {
            "total": total,
            "blocks": blocks,
            "reviews": reviews,
            "safe": safe,
            "block_rate": round(blocks / total * 100, 2) if total > 0 else 0.0,
        }

    def _log(self, message: str, source: str = "browser_safety"):
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        print("[%s] [%s] %s" % (timestamp, source, message))


# Test/demonstration mode
if __name__ == "__main__":
    print("=== Browser Safety Test ===")

    # Create safety instance
    safety = BrowserSafety()

    # Block a sample URL
    safety.block_url("http://example-phishing-site.com")
    print("Blocked phishing URL")

    # Evaluate safe action
    safe_action = {
        "action_type": "navigate",
        "url": "http://safe-site.com",
        "content": "Opening a safe website"
    }
    event = safety.evaluate_action(safe_action)
    print("Safe action evaluated: " + event.safety_status.value)

    # Evaluate potentially dangerous action
    dangerous_action = {
        "action_type": "navigate",
        "url": "http://example-malware-site.com",
        "content": "Downloading from unknown source"
    }
    event2 = safety.evaluate_action(dangerous_action)
    print("Dangerous action evaluated: " + event2.safety_status.value)
    print("Reasons: " + ", ".join(event2.reasons))

    # Get stats
    stats = safety.get_event_stats()
    print("Event stats: " + str(stats))

    print("=== Browser Safety Test Complete ===")