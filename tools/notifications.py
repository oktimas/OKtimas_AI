#!/usr/bin/env python
"""
Notifications v1.0 - Alert System.

Professional notification/alert system supporting:
- Multi-channel alert delivery (system, notification, logging)
- Severity-based alert prioritization
- Integration with desktop_safety, watch_mode, and guardrails_v2
- Alert deduplication and tracking
- Observability tracing for notification activities
"""

from dataclasses import dataclass, field
import time
import uuid
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple


class NotificationChannel(Enum):
    """Enum representing notification channels."""
    SYSTEM = "system"
    CONSOLE = "console"
    LOG = "log"
    POPUP = "popup"
    EMAIL = "email"
    TELEGRAM = "telegram"


class NotificationStatus(Enum):
    """Enum representing notification status."""
    SENT = "sent"
    DEFERRED = "deferred"
    FAILED = "failed"
    DISMISSED = "dismissed"


@dataclass
class Alert:
    """Represents an alert to be notified."""
    alert_id: str
    title: str
    message: str
    severity: str  # low, medium, high, critical
    channel: NotificationChannel
    timestamp: float
    dismissed: bool = False
    acknowledged: bool = False
    related_event: Optional[str] = None  # event_id reference


@dataclass
class UserNotificationProfile:
    """Represents user-specific notification preferences."""
    user_id: str
    enabled_channels: List[NotificationChannel] = field(default_factory=lambda: [NotificationChannel.SYSTEM, NotificationChannel.CONSOLE])
    severity_filter: str = "medium"  # low, medium, high, critical
    quiet_hours_start: str = "22:00"
    quiet_hours_end: "str" = "06:00"
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)


class Notifications:
    """Professional Notifications implementation supporting:
    - Multi-channel alert delivery (system, notification, logging)
    - Severity-based alert prioritization
    - Integration with desktop_safety, watch_mode, and guardrails_v2
    - Alert deduplication and tracking
    - Observability tracing for notification activities
    """

    def __init__(self, profile: Optional[UserNotificationProfile] = None):
        self.profile = profile or UserNotificationProfile(user_id="default")
        self.alert_id_counter = 0
        self.sent_alerts: List[Alert] = []
        self.dismissed_alerts: List[Alert] = []
        self.desktop_safety = None  # Will be set externally
        self.watch_mode = None  # Will be set externally
        self.guardrails = None  # Will be set externally
        self.observability = None  # Will be set externally

    def set_guardrails(self, guardrails):
        """Set guardrails integration."""
        self.guardrails = guardrails

    def set_desktop_safety(self, safety):
        """Set desktop safety integration."""
        self.desktop_safety = safety

    def set_watch_mode(self, watch_mode):
        """Set watch mode integration."""
        self.watch_mode = watch_mode

    def set_observability(self, observability):
        """Set observability integration."""
        self.observability = observability

    def send_alert(self, title: str, message: str, severity: str = "medium", 
                   channel: Optional[NotificationChannel] = None) -> Alert:
        """Send an alert notification."""
        # Check severity filter
        if severity not in self._get_allowed_severities():
            if self.observability:
                self.observability.increment_counter("notifications_filtered")
            return None

        # Deduplication check - don't send similar alerts too quickly
        if self._is_duplicate_alert(message, severity):
            if self.observability:
                self.observability.increment_counter("notifications_duplicate")
            return None

        alert_id = str(uuid.uuid4())
        timestamp = time.time()
        channel = channel or NotificationChannel.SYSTEM

        alert = Alert(
            alert_id=alert_id,
            title=title,
            message=message,
            severity=severity,
            channel=channel,
            timestamp=timestamp,
        )

        # Send based on channel
        sent = self._deliver_alert(alert)

        if sent:
            self.sent_alerts.append(alert)
            self.alert_id_counter += 1

            # Record observability if available
            if self.observability:
                self.observability.increment_counter("notifications_total")
                self.observability.increment_counter(f"notifications_{severity}")

            return alert
        else:
            alert.status = NotificationStatus.FAILED
            if self.observability:
                self.observability.increment_counter("notifications_failed")
            return None

    def _get_allowed_severities(self) -> List[str]:
        """Get allowed severity levels based on profile."""
        return [self.profile.severity_filter]

    def _is_duplicate_alert(self, message: str, severity: str) -> bool:
        """Check if alert is a duplicate of recent alerts."""
        recent = [a for a in self.sent_alerts[-10:] if a.message == message and a.severity == severity]
        return len(recent) > 0

    def _deliver_alert(self, alert: Alert) -> bool:
        """Deliver alert through configured channels."""
        # Log the alert
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        log_msg = f"[{timestamp}] [{alert.severity.upper()}] {alert.title}: {alert.message}"
        
        # Console/log output
        print(log_msg)
        
        # Check if channel is enabled
        if alert.channel in self.profile.enabled_channels:
            # For system channel, always "send"
            if alert.channel == NotificationChannel.SYSTEM:
                return True
            # For console, always "send"
            elif alert.channel == NotificationChannel.CONSOLE:
                return True
            # For popup, would show GUI notification
            elif alert.channel == NotificationChannel.POPUP:
                # In demo mode, just log
                return True
            # For email/telegram, would send actual message
            elif alert.channel in (NotificationChannel.EMAIL, NotificationChannel.TELEGRAM):
                # Check quiet hours
                if self._in_quiet_hours():
                    alert.status = NotificationStatus.DEFERRED
                    return False
                return True
        
        return False

    def _in_quiet_hours(self) -> bool:
        """Check if current time is within quiet hours."""
        from datetime import datetime
        now = datetime.now()
        current_time = now.strftime("%H:%M")
        return self.profile.quiet_hours_start <= current_time <= self.profile.quiet_hours_end

    def dismiss_alert(self, alert_id: str) -> bool:
        """Dismiss an alert."""
        for alert in self.sent_alerts:
            if alert.alert_id == alert_id:
                alert.dismissed = True
                alert.acknowledged = True
                self.dismissed_alerts.append(alert)
                self.sent_alerts.remove(alert)
                if self.observability:
                    self.observability.increment_counter("notifications_dismissed")
                return True
        return False

    def acknowledge_alert(self, alert_id: str) -> bool:
        """Acknowledge an alert."""
        for alert in self.sent_alerts:
            if alert.alert_id == alert_id:
                alert.acknowledged = True
                if self.observability:
                    self.observability.increment_counter("notifications_acknowledged")
                return True
        return False

    def get_stats(self) -> dict:
        """Get notification statistics."""
        total_sent = len(self.sent_alerts)
        total_dismissed = len(self.dismissed_alerts)
        
        if total_sent == 0:
            return {"total_alerts": 0, "sent": 0, "dismissed": 0, "acknowledged": 0, "rate": 0.0}

        # Count by severity
        severity_counts = {}
        for alert in self.sent_alerts:
            severity_counts[alert.severity] = severity_counts.get(alert.severity, 0) + 1

        # Count by channel
        channel_counts = {}
        for alert in self.sent_alerts:
            channel_counts[alert.channel.value] = channel_counts.get(alert.channel.value, 0) + 1

        return {
            "total_alerts": total_sent + total_dismissed,
            "sent": total_sent,
            "dismissed": total_dismissed,
            "acknowledged": sum(1 for a in self.sent_alerts if a.acknowledged),
            "rate": round(total_sent / (total_sent + total_dismissed) * 100, 2) if (total_sent + total_dismissed) > 0 else 0.0,
            "by_severity": severity_counts,
            "by_channel": channel_counts,
        }

    def get_recent_alerts(self, limit: int = 10) -> List[Alert]:
        """Get recent alerts."""
        return self.sent_alerts[-limit:] if self.sent_alerts else []

    def set_profile(self, profile: UserNotificationProfile):
        """Set the notification profile."""
        self.profile = profile

    def get_profile(self) -> UserNotificationProfile:
        """Get the current notification profile."""
        return self.profile

    def _log(self, message: str, source: str = "notifications"):
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        print("[%s] [%s] %s" % (timestamp, source, message))


# Test/demonstration mode
if __name__ == "__main__":
    print("=== Notifications Test ===")

    # Create notifications instance
    notif = Notifications()

    # Set up profile
    profile = UserNotificationProfile(
        user_id="test_user",
        enabled_channels=[NotificationChannel.SYSTEM, NotificationChannel.CONSOLE, NotificationChannel.POPUP],
        severity_filter="medium",
        quiet_hours_start="22:00",
        quiet_hours_end="06:00"
    )
    notif.set_profile(profile)

    # Send alerts
    alert1 = notif.send_alert("Safety Warning", "PII detected in screen content", severity="high")
    print(f"Alert 1 sent: {alert1 is not None}")

    alert2 = notif.send_alert("Info", "System running normally", severity="low")
    print(f"Alert 2 sent: {alert2 is not None}")

    alert3 = notif.send_alert("Critical", "Dangerous content detected", severity="critical")
    print(f"Alert 3 sent: {alert3 is not None}")

    # Get stats
    stats = notif.get_stats()
    print(f"Stats: {stats}")

    # Acknowledge alert
    if alert1:
        notif.acknowledge_alert(alert1.alert_id)
        print(f"Alert 1 acknowledged")

    # Dismiss alert
    if alert2:
        notif.dismiss_alert(alert2.alert_id)
        print(f"Alert 2 dismissed")

    # Get updated stats
    stats2 = notif.get_stats()
    print(f"Updated Stats: {stats2}")

    print("=== Notifications Test Complete ===")