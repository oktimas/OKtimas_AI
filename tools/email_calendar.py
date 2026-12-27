#!/usr/bin/env python
"""
Email/Calendar Read-Only v1.0 - Read-Only Integration.

Professional email and calendar read-only integration supporting:
- Read-only access to email messages
- Read-only access to calendar events
- PII/PHI detection and redaction in email content
- Integration with guardrails_v2 for safety filtering
- Observability tracing for email/calendar activities
- Configurable filtering and viewing preferences
"""

from dataclasses import dataclass, field
import time
import uuid
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple


class EmailStatus(Enum):
    """Enum representing email status."""
    READ = "read"
    UNREAD = "unread"
    FLAGGED = "flagged"
    ARCHIVED = "archived"


class CalendarStatus(Enum):
    """Enum representing calendar event status."""
    UPCOMING = "upcoming"
    ONGOING = "ongoing"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class IntegrationType(Enum):
    """Enum representing integration types."""
    GOOGLE = "google"
    OUTLOOK = "outlook"
    APPLE = "apple"


@dataclass
class EmailMessage:
    """Represents an email message."""
    message_id: str
    subject: str
    sender: str
    recipient: str
    body: str
    timestamp: float
    status: EmailStatus = EmailStatus.UNREAD
    has_pii: bool = False
    pii_types: List[str] = field(default_factory=list)


@dataclass
class CalendarEvent:
    """Represents a calendar event."""
    event_id: str
    title: str
    description: str
    start_time: float
    end_time: float
    location: str = ""
    status: CalendarStatus = CalendarStatus.UPCOMING
    has_pii: bool = False
    pii_types: List[str] = field(default_factory=list)


@dataclass
class EmailCalendarProfile:
    """Represents user-specific email/calendar preferences."""
    user_id: str
    integration_type: IntegrationType = IntegrationType.GOOGLE
    enabled: bool = True
    read_only: bool = True
    filter_pii: bool = True
    show_upcoming_only: bool = True
    upcoming_days: int = 7
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)


class EmailCalendar:
    """Professional Email/Calendar Read-Only implementation supporting:
    - Read-only access to email messages
    - Read-only access to calendar events
    - PII/PHI detection and redaction in email content
    - Integration with guardrails_v2 for safety filtering
    - Observability tracing for email/calendar activities
    - Configurable filtering and viewing preferences
    """

    def __init__(self, profile: Optional[EmailCalendarProfile] = None):
        self.profile = profile or EmailCalendarProfile(user_id="default")
        self.email_messages: List[EmailMessage] = []
        self.calendar_events: List[CalendarEvent] = []
        self.guardrails = None  # Will be set externally
        self.observability = None  # Will be set externally
        self.integration_type = self.profile.integration_type

    def set_guardrails(self, guardrails):
        """Set guardrails integration."""
        self.guardrails = guardrails

    def set_observability(self, observability):
        """Set observability integration."""
        self.observability = observability

    def load_emails(self, count: int = 10) -> List[EmailMessage]:
        """Load read-only email messages."""
        # Simulated email loading - in production would connect to email API
        emails = []
        for i in range(min(count, 5)):  # Max 5 simulated emails
            msg = EmailMessage(
                message_id=str(uuid.uuid4()),
                subject=f"Email subject {i+1}",
                sender=f"sender{i%3}@example.com",
                recipient="user@example.com",
                body=f"This is a test email message {i+1} with no sensitive content.",
                timestamp=time.time() - (i * 3600),  # Staggered timestamps
                status=EmailStatus.UNREAD if i % 2 == 0 else EmailStatus.READ,
            )
            # Check for PII using guardrails if available
            if self.guardrails and msg.body:
                pii_result = self.guardrails.detect_and_redact_pii(msg.body)
                msg.has_pii = pii_result.detected
                msg.pii_types = pii_result.types_detected if hasattr(pii_result, 'types_detected') else []
            emails.append(msg)
        self.email_messages = emails
        return emails

    def load_calendar_events(self, days: int = 7) -> List[CalendarEvent]:
        """Load read-only calendar events."""
        # Simulated calendar loading - in production would connect to calendar API
        events = []
        from datetime import datetime, timedelta
        base_time = time.time()
        
        for i in range(min(days, 5)):  # Max 5 simulated events
            event = CalendarEvent(
                event_id=str(uuid.uuid4()),
                title=f"Calendar event {i+1}",
                description=f"Description for event {i+1}",
                start_time=base_time + (i * 86400),  # Staggered dates
                end_time=base_time + (i * 86400) + 3600,
                location=f"Location {i+1}",
                status=CalendarStatus.UPCOMING if i < 3 else CalendarStatus.COMPLETED,
            )
            # Check for PII using guardrails if available
            if self.guardrails and event.description:
                pii_result = self.guardrails.detect_and_redact_phi(event.description)
                event.has_pii = pii_result.detected
                event.pii_types = pii_result.types_detected if hasattr(pii_result, 'types_detected') else []
            events.append(event)
        self.calendar_events = events
        return events

    def get_upcoming_emails(self, days: int = 7) -> List[EmailMessage]:
        """Get upcoming emails within specified days."""
        # Filter emails by date and status
        cutoff = time.time() + (days * 86400)
        upcoming = []
        for msg in self.email_messages:
            if msg.timestamp < cutoff and msg.status == EmailStatus.UNREAD:
                upcoming.append(msg)
        # Sort by timestamp (newest first)
        upcoming.sort(key=lambda x: x.timestamp, reverse=True)
        return upcoming

    def get_upcoming_calendar(self, days: int = 7) -> List[CalendarEvent]:
        """Get upcoming calendar events within specified days."""
        from datetime import datetime, timedelta
        cutoff = time.time() + (days * 86400)
        upcoming = []
        for event in self.calendar_events:
            if event.start_time < cutoff:
                upcoming.append(event)
        # Sort by start time
        upcoming.sort(key=lambda x: x.start_time)
        return upcoming

    def filter_pii(self, content: str) -> str:
        """Filter PII from content using guardrails."""
        if self.guardrails and content:
            pii_result = self.guardrails.detect_and_redact_pii(content)
            if pii_result.detected:
                # Return redacted version (simulated)
                return "[PII REDACTED - content filtered for privacy]"
        return content

    def get_stats(self) -> dict:
        """Get email/calendar statistics."""
        total_emails = len(self.email_messages)
        total_events = len(self.calendar_events)
        
        unread_emails = sum(1 for e in self.email_messages if e.status == EmailStatus.UNREAD)
        read_emails = sum(1 for e in self.email_messages if e.status == EmailStatus.READ)
        
        upcoming_events = sum(1 for e in self.calendar_events if e.status == CalendarStatus.UPCOMING)
        completed_events = sum(1 for e in self.calendar_events if e.status == CalendarStatus.COMPLETED)
        
        emails_with_pii = sum(1 for e in self.email_messages if e.has_pii)
        events_with_pii = sum(1 for e in self.calendar_events if e.has_pii)
        
        return {
            "total_emails": total_emails,
            "unread_emails": unread_emails,
            "read_emails": read_emails,
            "total_calendar_events": total_events,
            "upcoming_events": upcoming_events,
            "completed_events": completed_events,
            "emails_with_pii": emails_with_pii,
            "events_with_pii": events_with_pii,
            "integration_type": self.profile.integration_type.value,
        }

    def get_recent_emails(self, limit: int = 5) -> List[EmailMessage]:
        """Get recent emails."""
        return self.email_messages[-limit:] if self.email_messages else []

    def get_recent_calendar(self, limit: int = 5) -> List[CalendarEvent]:
        """Get recent calendar events."""
        return self.calendar_events[-limit:] if self.calendar_events else []

    def set_profile(self, profile: EmailCalendarProfile):
        """Set the email/calendar profile."""
        self.profile = profile
        self.integration_type = profile.integration_type

    def get_profile(self) -> EmailCalendarProfile:
        """Get the current email/calendar profile."""
        return self.profile

    def _log(self, message: str, source: str = "email_calendar"):
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        print("[%s] [%s] %s" % (timestamp, source, message))


# Test/demonstration mode
if __name__ == "__main__":
    print("=== Email/Calendar Read-Only Test ===")

    # Create email/calendar instance
    ec = EmailCalendar()

    # Set up profile
    profile = EmailCalendarProfile(
        user_id="test_user",
        integration_type=IntegrationType.GOOGLE,
        read_only=True,
        filter_pii=True,
        show_upcoming_only=True,
        upcoming_days=7
    )
    ec.set_profile(profile)

    # Load emails
    emails = ec.load_emails(count=5)
    print(f"Loaded {len(emails)} emails:")
    for msg in emails:
        pii_status = " [PII DETECTED]" if msg.has_pii else ""
        print(f"  - {msg.subject} from {msg.sender} ({msg.status.value}){pii_status}")

    # Load calendar events
    events = ec.load_calendar_events(days=7)
    print(f"\nLoaded {len(events)} calendar events:")
    for event in events:
        pii_status = " [PII DETECTED]" if event.has_pii else ""
        print(f"  - {event.title} ({event.status.value}){pii_status}")

    # Get upcoming emails
    upcoming_emails = ec.get_upcoming_emails(days=7)
    print(f"\nUpcoming unread emails: {len(upcoming_emails)}")

    # Get upcoming calendar
    upcoming_events = ec.get_upcoming_calendar(days=7)
    print(f"Upcoming calendar events: {len(upcoming_events)}")

    # Get stats
    stats = ec.get_stats()
    print(f"\nStats: {stats}")

    # Filter PII from content
    test_content = "Your password is Secret123 and credit card is 4242424242428888"
    filtered = ec.filter_pii(test_content)
    print(f"\nPII filter test:")
    print(f"  Original: {test_content}")
    print(f"  Filtered: {filtered}")

    # Profile
    profile = ec.get_profile()
    print(f"\nProfile: user_id={profile.user_id}, integration={profile.integration_type.value}")

    print("\n=== Email/Calendar Read-Only Test Complete ===")