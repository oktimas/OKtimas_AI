#!/usr/bin/env python
"""
Watch Mode v1.0 - Monitoring Mode Setup.

Professional watch/monitoring mode implementation supporting:
- Multi-mode monitoring (active, passive, scheduled)
- Event detection and alert triggering
- Integration with desktop_safety and screen_v2
- Observability tracing for monitoring activities
- Configurable monitoring thresholds and scopes
"""

from dataclasses import dataclass, field
import time
import uuid
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple


class WatchModeStatus(Enum):
    """Enum representing watch mode status."""
    ACTIVE = "active"
    PASSIVE = "passive"
    SCHEDULED = "scheduled"
    PAUSED = "paused"
    STOPPED = "stopped"
    BLOCK = "block"


class MonitoringEventType(Enum):
    """Enum representing types of monitoring events."""
    SCREEN_CHANGE = "screen_change"
    SAFETY_VIOLATION = "safety_violation"
    APP_LAUNCH = "app_launch"
    WINDOW_SWITCH = "window_switch"
    KEYBOARD_INPUT = "keyboard_input"
    MOUSE_CLICK = "mouse_click"
    VOICE_COMMAND = "voice_command"
    BROWSER_NAVIGATE = "browser_navigate"


@dataclass
class MonitoringEvent:
    """Represents a monitoring event."""
    event_id: str
    event_type: MonitoringEventType
    timestamp: float
    source: str
    content: str
    safety_status: WatchModeStatus
    severity: str = "low"
    requires_action: bool = False


@dataclass
class WatchModeProfile:
    """Represents user-specific watch mode preferences."""
    user_id: str
    monitoring_mode: str = "active"  # active, passive, scheduled
    monitored_apps: List[str] = field(default_factory=list)
    monitored_keywords: List[str] = field(default_factory=list)
    alert_threshold: str = "medium"  # low, medium, high
    auto_response: bool = False
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)


class WatchMode:
    """Professional Watch Mode implementation supporting:
    - Multi-mode monitoring (active, passive, scheduled)
    - Event detection and alert triggering
    - Integration with desktop_safety and screen_v2
    - Observability tracing for monitoring activities
    - Configurable monitoring thresholds and scopes
    """

    def __init__(self, profile: Optional[WatchModeProfile] = None):
        self.profile = profile or WatchModeProfile(user_id="default")
        self.monitoring_mode = self.profile.monitoring_mode
        self.event_id_counter = 0
        self.monitored_events: List[MonitoringEvent] = []
        self.desktop_safety = None  # Will be set externally
        self.screen_monitor = None  # Will be set externally
        self.observability = None  # Will be set externally
        self.is_running = False

    def set_desktop_safety(self, safety):
        """Set desktop safety integration."""
        self.desktop_safety = safety

    def set_screen_monitor(self, screen_monitor):
        """Set screen monitoring integration."""
        self.screen_monitor = screen_monitor

    def set_observability(self, observability):
        """Set observability integration."""
        self.observability = observability

    def start(self) -> WatchModeStatus:
        """Start watch mode monitoring."""
        self.is_running = True
        self.monitoring_mode = self.profile.monitoring_mode
        if self.observability:
            self.observability.increment_counter("watch_mode_start")
        return WatchModeStatus.ACTIVE

    def stop(self) -> WatchModeStatus:
        """Stop watch mode monitoring."""
        self.is_running = False
        self.monitoring_mode = WatchModeStatus.STOPPED
        if self.observability:
            self.observability.increment_counter("watch_mode_stop")
        return WatchModeStatus.STOPPED

    def record_event(self, event_type: MonitoringEventType, source: str, content: str) -> MonitoringEvent:
        """Record a monitoring event."""
        timestamp = time.time()
        safety_status = WatchModeStatus.ACTIVE

        # Check with desktop_safety if available
        if self.desktop_safety:
            action = {
                "action_type": event_type.value,
                "source": source,
                "content": content
            }
            # Evaluate safety - simplified for watch mode
            if self.desktop_safety.profile and self.desktop_safety.profile.blocked_apps:
                if source in self.desktop_safety.profile.blocked_apps:
                    safety_status = WatchModeStatus.BLOCK  # Would need proper eval

        event = MonitoringEvent(
            event_id=str(uuid.uuid4()),
            event_type=event_type,
            timestamp=timestamp,
            source=source,
            content=content,
            safety_status=safety_status,
            severity="high" if safety_status == WatchModeStatus.BLOCK else "medium",
            requires_action=safety_status == WatchModeStatus.BLOCK,
        )

        # Log the event
        self.monitored_events.append(event)
        if len(self.monitored_events) > 500:
            self.monitored_events = self.monitored_events[-250:]

        # Record observability if available
        if self.observability:
            self.observability.increment_counter("watch_events_total")
            if safety_status == WatchModeStatus.BLOCK:
                self.observability.increment_counter("watch_alerts")

        return event

    def get_stats(self) -> dict:
        """Get watch mode statistics."""
        total = len(self.monitored_events)
        if total == 0:
            return {"total_events": 0, "active": 0, "blocks": 0, "safe": 0}

        blocks = sum(1 for e in self.monitored_events if e.safety_status == WatchModeStatus.BLOCK)
        active = sum(1 for e in self.monitored_events if e.safety_status == WatchModeStatus.ACTIVE)
        safe = sum(1 for e in self.monitored_events if e.safety_status == WatchModeStatus.PASSIVE)

        return {
            "total_events": total,
            "active": active,
            "blocks": blocks,
            "safe": safe,
            "block_rate": round(blocks / total * 100, 2) if total > 0 else 0.0,
        }

    def set_profile(self, profile: WatchModeProfile):
        """Set the watch mode profile."""
        self.profile = profile
        self.monitoring_mode = profile.monitoring_mode

    def get_profile(self) -> WatchModeProfile:
        """Get the current watch mode profile."""
        return self.profile

    def _log(self, message: str, source: str = "watch_mode"):
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        print("[%s] [%s] %s" % (timestamp, source, message))


# Test/demonstration mode
if __name__ == "__main__":
    print("=== Watch Mode Test ===")

    # Create watch mode instance
    watch = WatchMode()

    # Set up profile
    profile = WatchModeProfile(
        user_id="test_user",
        monitoring_mode="active",
        monitored_apps=["calculator.exe", "notepad.exe"],
        monitored_keywords=["password", "credit card", "ssn"],
        alert_threshold="high",
        auto_response=True
    )
    watch.set_profile(profile)

    # Start watch mode
    status = watch.start()
    print(f"Started watch mode: {status.value}")

    # Record some events
    event1 = watch.record_event(MonitoringEventType.APP_LAUNCH, "system", "Calculator launched")
    print(f"Event 1: {event1.event_type.value} - {event1.safety_status.value}")
    print(f"  Requires action: {event1.requires_action}")

    event2 = watch.record_event(MonitoringEventType.KEYBOARD_INPUT, "browser", "User typed: password=secret123")
    print(f"Event 2: {event2.event_type.value} - {event2.safety_status.value}")
    print(f"  Requires action: {event2.requires_action}")

    event3 = watch.record_event(MonitoringEventType.WINDOW_SWITCH, "system", "Switched to notepad")
    print(f"Event 3: {event3.event_type.value} - {event3.safety_status.value}")

    # Get stats
    stats = watch.get_stats()
    print(f"Stats: {stats}")

    # Stop watch mode
    watch.stop()
    print("Stopped watch mode")

    print("=== Watch Mode Test Complete ===")