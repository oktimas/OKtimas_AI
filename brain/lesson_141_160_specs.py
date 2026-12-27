"""Curated specs for Hassan's email/calendar/task list (#141-#160, 2026-12-17) — generated.

Source: `brain/data/empire_user_list_141_160.txt` resolved against live GitHub in
`brain/data/empire_batch_141_160_status.json`.  9 of the 20 rows were integrated
by earlier lists and are never re-integrated; the 11 rows below are the ones
that are genuinely new.  SPECS[num] = (domain, summary).
"""
from __future__ import annotations

LIST_ID = "141_160"
COUNT = 11

SPECS = {
    141: ('email-server', 'mail-parser (SpamScope) — Python email parsing library that turns raw MIME messages into structured headers, bodies and attachments: mail plan, auth check and budget. (Listed as SpamScanner/mail-parser; resolved to its real owner SpamScope/mail-parser — owner-typo alias, Apache-2.0 file proof.)'),
    142: ('email-server', 'talon — Mailgun email content extraction library: quoted-reply and signature stripping, HTML/plain body splitting and attachment handling for inbound mail pipelines; mail plan, auth check and budget.'),
    143: ('email-server', 'EmailEngine — headless email client / sync service bridging IMAP/SMTP and Gmail/Outlook APIs with accounts, messages and webhooks: mail plan, auth check and budget. Custom proprietary EmailEngine License v3.1: clean-room attribution only, no upstream code copied; running upstream requires a commercial license from Postal Systems OÜ.'),
    144: ('email-server', 'nylas-python — Python SDK for the Nylas email/calendar/contacts API (messages, threads, events, auth): mail plan, auth check and budget.'),
    146: ('datetime', 'caldav — Python CalDAV client for calendar servers (events, todos, recurrence, sync): time plan, timezone check and duration budget. Dual GPL-3.0-or-later OR Apache-2.0; Apache-2.0 option chosen from COPYING.APACHE, clean-room only.'),
    147: ('datetime', 'ical.js — parser/serializer for iCalendar (RFC 5545) and vCard (RFC 6350) data with timezone and recurrence handling: time plan, timezone check and duration budget.'),
    148: ('datetime', 'rrule — JavaScript recurrence-rule library for iCalendar RRULE, EXDATE and RDATE expansion: time plan, timezone check and duration budget.'),
    149: ('scheduling', 'khal — terminal calendar application over local vdir/CalDAV storage (events, recurrence, alerts, agenda): cron check, schedule plan, queue plan and retry policy.'),
    150: ('datetime', 'vdirsyncer — synchronizes calendars and contacts between CalDAV/CardDAV servers and local vdir collections: time plan, timezone check and duration budget.'),
    151: ('task-queue', 'Taskwarrior — command-line task manager (projects, priorities, due dates, dependencies, filters and hooks): task queue plan, queue check and backlog budget.'),
    155: ('email-server', 'mailparser — Node.js MIME email parser (headers, addresses, HTML/plain text, attachments and embedded images): mail plan, auth check and budget.'),
}
