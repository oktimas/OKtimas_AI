#!/usr/bin/env python3
"""Generate `brain/lesson_141_160_specs.py` + `brain/programme_lesson_141_160.py`.

Hassan's email/calendar/task repo list (numbers 141-160, 2026-12-17).  9 of the
20 rows were already integrated by earlier lists and are never re-integrated;
11 verified-new rows get a curated spec and a clean-room native module.

Inputs
    brain/data/empire_batch_141_160_status.json     verdict per row (live GitHub + manifest)
    brain/data/empire_batch_141_160_licenses.json   licence evidence per new row

Outputs
    brain/lesson_141_160_specs.py        SPECS[num] = (domain, summary)   — curated
    brain/programme_lesson_141_160.py    LESSON_SLUGS / COUNT / SHA256    — generated

    python scripts/gen_batch_141_160_specs.py --check
    python scripts/gen_batch_141_160_specs.py
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

STATUS_FILE = ROOT / "brain" / "data" / "empire_batch_141_160_status.json"
BRAIN = ROOT / "brain"
LIST_ID = "141_160"

# num -> (domain, summary).  All four domains already exist in the empire
# vocabulary — this batch adds NO domain and NO op.
CURATED: dict[int, tuple[str, str]] = {
    141: ("email-server",
          "mail-parser (SpamScope) — Python email parsing library that turns raw "
          "MIME messages into structured headers, bodies and attachments: mail plan, "
          "auth check and budget. (Listed as SpamScanner/mail-parser; resolved to "
          "its real owner SpamScope/mail-parser — owner-typo alias, Apache-2.0 file proof.)"),
    142: ("email-server",
          "talon — Mailgun email content extraction library: quoted-reply and "
          "signature stripping, HTML/plain body splitting and attachment handling "
          "for inbound mail pipelines; mail plan, auth check and budget."),
    143: ("email-server",
          "EmailEngine — headless email client / sync service bridging IMAP/SMTP "
          "and Gmail/Outlook APIs with accounts, messages and webhooks: mail plan, "
          "auth check and budget. Custom proprietary EmailEngine License v3.1: "
          "clean-room attribution only, no upstream code copied; running upstream "
          "requires a commercial license from Postal Systems OÜ."),
    144: ("email-server",
          "nylas-python — Python SDK for the Nylas email/calendar/contacts API "
          "(messages, threads, events, auth): mail plan, auth check and budget."),
    146: ("datetime",
          "caldav — Python CalDAV client for calendar servers (events, todos, "
          "recurrence, sync): time plan, timezone check and duration budget. "
          "Dual GPL-3.0-or-later OR Apache-2.0; Apache-2.0 option chosen from "
          "COPYING.APACHE, clean-room only."),
    147: ("datetime",
          "ical.js — parser/serializer for iCalendar (RFC 5545) and vCard "
          "(RFC 6350) data with timezone and recurrence handling: time plan, "
          "timezone check and duration budget."),
    148: ("datetime",
          "rrule — JavaScript recurrence-rule library for iCalendar RRULE, "
          "EXDATE and RDATE expansion: time plan, timezone check and duration budget."),
    149: ("scheduling",
          "khal — terminal calendar application over local vdir/CalDAV storage "
          "(events, recurrence, alerts, agenda): cron check, schedule plan, "
          "queue plan and retry policy."),
    150: ("datetime",
          "vdirsyncer — synchronizes calendars and contacts between CalDAV/"
          "CardDAV servers and local vdir collections: time plan, timezone check "
          "and duration budget."),
    151: ("task-queue",
          "Taskwarrior — command-line task manager (projects, priorities, due "
          "dates, dependencies, filters and hooks): task queue plan, queue check "
          "and backlog budget."),
    155: ("email-server",
          "mailparser — Node.js MIME email parser (headers, addresses, HTML/plain "
          "text, attachments and embedded images): mail plan, auth check and budget."),
}

SPECS_TEMPLATE = '''"""Curated specs for Hassan's email/calendar/task list (#141-#160, 2026-12-17) — generated.

Source: `brain/data/empire_user_list_141_160.txt` resolved against live GitHub in
`brain/data/empire_batch_141_160_status.json`.  9 of the 20 rows were integrated
by earlier lists and are never re-integrated; the {count} rows below are the ones
that are genuinely new.  SPECS[num] = (domain, summary).
"""
from __future__ import annotations

LIST_ID = "{list_id}"
COUNT = {count}

SPECS = {{
{body}
}}
'''

PROGRAMME_TEMPLATE = '''"""User list #141-#160 — Hassan's email/calendar/task repo batch (2026-12-17), generated.

The full 20-row list, verified row by row against the live GitHub API and the
current manifest.  Every row keeps Hassan's original number (#141-#160); rows
that an earlier list already owned are listed here as well, but
`programme_canon.canonical_slugs` dedupes them, so nothing is ever integrated
twice.  Row #141 was pasted as SpamScanner/mail-parser (404); its real owner is
SpamScope/mail-parser and that resolution is recorded in the evidence files.

Source of truth: `brain/data/empire_user_list_141_160.txt` (exact order, never
renumbered).  Regenerate with `python scripts/gen_batch_141_160_specs.py`.

Verdicts: {integrated} already integrated · {new} new (seeded by this batch) ·
{missing} with no verifiable upstream repo.
Slugs: {count} canonical (owner-typo alias + upstream renames resolved)
SHA-256 of the joined list: {sha}
"""
from __future__ import annotations

LIST_ID = "{list_id}"
COUNT = {count}
SHA256 = "{sha}"

LESSON_SLUGS: tuple[str, ...] = (
{body}
)
'''


def rows() -> list[dict]:
    data = json.loads(STATUS_FILE.read_text(encoding="utf-8"))
    return list(data.get("rows") or [])


def render_specs() -> tuple[Path, str, int]:
    out = []
    for num in sorted(CURATED):
        domain, summary = CURATED[num]
        out.append("    %d: (%r, %r)," % (num, domain, summary))
    body = "\n".join(out)
    return (BRAIN / "lesson_141_160_specs.py",
            SPECS_TEMPLATE.format(list_id=LIST_ID, count=len(CURATED), body=body),
            len(CURATED))


def render_programme(all_rows: list[dict]) -> tuple[Path, str, int]:
    slugs: list[str] = []
    seen: set[str] = set()
    for r in all_rows:
        # Rows owned by an earlier list keep that owning slug (they are never
        # re-integrated, even where GitHub later renamed the upstream repo);
        # new rows use the verified canonical slug.
        slug = str(r.get("programme_slug") or r.get("canonical")
                   or r.get("listed_as") or "")
        if not slug or slug.lower() in seen:
            continue
        seen.add(slug.lower())
        slugs.append(slug)
    sha = hashlib.sha256("\n".join(slugs).encode("utf-8")).hexdigest()
    body = "\n".join("    %r," % s for s in slugs)
    counts = {v: sum(1 for r in all_rows if r.get("verdict") == v)
              for v in ("integrated", "new", "missing")}
    return (BRAIN / "programme_lesson_141_160.py",
            PROGRAMME_TEMPLATE.format(list_id=LIST_ID, count=len(slugs), sha=sha,
                                      body=body, **counts),
            len(slugs))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    all_rows = rows()
    targets = [render_specs(), render_programme(all_rows)]
    stale = 0
    for path, text, count in targets:
        current = path.read_text(encoding="utf-8") if path.exists() else ""
        state = "ok" if current == text else "stale"
        if state == "stale":
            stale += 1
            if not args.check:
                path.write_text(text, encoding="utf-8")
        print("%-40s %-5s rows=%d" % (path.name, state, count))
    if args.check and stale:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
