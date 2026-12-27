"""Read-only IMAP inbox access for the optional email assistant."""
from email import policy
from email.parser import BytesParser
from html.parser import HTMLParser
import imaplib
import os
import re
import threading
import time

try:
    from brain.skill_packs import automation
except Exception:
    automation = None
MAX_SCAN = 50
DEFAULT_LIMIT = 10
MAX_BODY_BYTES = 50_000
MAX_BODY_CHARS = 20_000
MAX_BODY_SEARCH_SCAN = 20
MAX_BODY_SEARCH_RESULTS = 10


class _TextOnlyHTML(HTMLParser):
    def __init__(self):
        super().__init__()
        self._ignored = 0
        self._parts = []

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._ignored += 1
        elif tag in ("br", "p", "div", "li"):
            self._parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._ignored:
            self._ignored -= 1
        elif tag in ("p", "div", "li"):
            self._parts.append("\n")

    def handle_data(self, data):
        if not self._ignored:
            self._parts.append(data)

    def text(self):
        return re.sub(r"\n{3,}", "\n\n", "".join(self._parts)).strip()


def _configured_connection():
    host = os.getenv("IMAP_HOST", "").strip()
    username = os.getenv("EMAIL_USER", "").strip()
    password = os.getenv("EMAIL_PASSWORD", "")
    if not host or not username or not password:
        raise ValueError(
            "IMAP inbox configure nahi hai. .env mein IMAP_HOST, "
            "IMAP_PORT (optional), EMAIL_USER, EMAIL_PASSWORD set karein."
        )

    try:
        port = int(os.getenv("IMAP_PORT", "993"))
    except ValueError as exc:
        raise ValueError("IMAP_PORT valid number hona chahiye.") from exc
    if not 1 <= port <= 65535:
        raise ValueError("IMAP_PORT 1 se 65535 ke darmiyan hona chahiye.")

    client = imaplib.IMAP4_SSL(host, port, timeout=15)
    client.login(username, password)
    status, _ = client.select("INBOX", readonly=True)
    if status != "OK":
        client.logout()
        raise imaplib.IMAP4.error("INBOX read-only mode mein open nahi hua.")
    return client


def _header_bytes(fetch_data):
    if not isinstance(fetch_data, list):
        return b""
    for item in fetch_data:
        if isinstance(item, tuple) and len(item) > 1 and isinstance(item[1], bytes):
            return item[1]
    return b""


def _extract_text_body(message):
    plain_parts = []
    html_parts = []
    parts = message.walk() if message.is_multipart() else [message]
    for part in parts:
        if (part.is_multipart()
                or part.get_content_disposition() == "attachment"
                or part.get_filename()):
            continue
        if part.get_content_type() not in ("text/plain", "text/html"):
            continue
        try:
            content = part.get_content()
        except (LookupError, UnicodeError, ValueError):
            payload = part.get_payload(decode=True) or b""
            content = payload.decode(part.get_content_charset() or "utf-8", "replace")
        if part.get_content_type() == "text/plain":
            plain_parts.append(str(content))
        else:
            html_parts.append(str(content))

    body = "\n".join(plain_parts).strip()
    if not body and html_parts:
        parser = _TextOnlyHTML()
        parser.feed("\n".join(html_parts))
        body = parser.text()
    return body


def _fetch_email(uid):
    uid = str(uid).strip()
    if not re.fullmatch(r"\d{1,20}", uid):
        raise ValueError("Email UID sirf numeric hona chahiye.")

    client = None
    try:
        client = _configured_connection()
        status, headers_data = client.uid(
            "FETCH", uid.encode("ascii"), "(BODY.PEEK[HEADER])")
        if status != "OK":
            raise imaplib.IMAP4.error(f"Email #{uid} ke headers fetch nahi hue.")
        raw_headers = _header_bytes(headers_data)
        if not raw_headers:
            raise imaplib.IMAP4.error(f"Email #{uid} nahi mili.")

        status, body_data = client.uid(
            "FETCH", uid.encode("ascii"),
            f"(BODY.PEEK[TEXT]<0.{MAX_BODY_BYTES}>)")
        if status != "OK":
            raise imaplib.IMAP4.error(f"Email #{uid} ka body fetch nahi hua.")
        raw_body = _header_bytes(body_data)
        message = BytesParser(policy=policy.default).parsebytes(
            raw_headers + b"\r\n" + raw_body)
        body = _extract_text_body(message)

        return {
            "uid": uid,
            "from": str(message.get("from", "(unknown sender)")),
            "subject": str(message.get("subject", "(no subject)")),
            "date": str(message.get("date", "(unknown date)")),
            "body": body[:MAX_BODY_CHARS],
            "truncated": len(body) > MAX_BODY_CHARS or len(raw_body) >= MAX_BODY_BYTES,
        }
    finally:
        if client is not None:
            try:
                client.logout()
            except (imaplib.IMAP4.error, OSError):
                pass


def read_message(uid):
    """Read a selected message body without changing its read/unread state."""
    try:
        email = _fetch_email(uid)
        body = email["body"] or "(Is email mein readable text body nahi mili.)"
        truncation = "\n\n⚠️ Body size limit ki wajah se email truncate ho sakti hai." if email["truncated"] else ""
        return (
            f"📨 Email #{email['uid']} — read-only\n"
            f"From: {email['from'][:300]}\n"
            f"Subject: {email['subject'][:300]}\n"
            f"Date: {email['date'][:150]}\n\n"
            f"{body}{truncation}"
        )
    except (imaplib.IMAP4.error, OSError, ValueError) as exc:
        return f"❌ IMAP email read error: {exc}"


def _collect_headers(limit, query=""):
    try:
        limit = int(limit)
    except (TypeError, ValueError):
        raise ValueError("Email limit valid number hona chahiye.") from None
    if not 1 <= limit <= MAX_SCAN:
        raise ValueError(f"Limit 1 se {MAX_SCAN} ke darmiyan rakhein.")

    client = None
    try:
        client = _configured_connection()
        status, data = client.uid("SEARCH", None, "ALL")
        if status != "OK":
            raise imaplib.IMAP4.error("Inbox search fail hua.")

        uids = data[0].split() if data and data[0] else []
        uids = sorted(uids, key=lambda value: int(value), reverse=True)[:MAX_SCAN]
        matches = []
        fetch_failures = 0
        search_text = str(query).strip().casefold()

        for uid in uids:
            status, fetched = client.uid("FETCH", uid, "(BODY.PEEK[HEADER])")
            if status != "OK":
                fetch_failures += 1
                continue
            raw_headers = _header_bytes(fetched)
            if not raw_headers:
                fetch_failures += 1
                continue
            message = BytesParser(policy=policy.default).parsebytes(raw_headers)
            subject = str(message.get("subject", "(no subject)"))
            sender = str(message.get("from", "(unknown sender)"))
            date = str(message.get("date", "(unknown date)"))
            if search_text and search_text not in f"{subject} {sender}".casefold():
                continue
            matches.append({
                "uid": uid.decode("ascii", "replace"),
                "from": sender,
                "subject": subject,
                "date": date,
            })
            if len(matches) >= limit:
                break
        return matches, fetch_failures
    finally:
        if client is not None:
            try:
                client.logout()
            except (imaplib.IMAP4.error, OSError):
                pass


def inbox(limit=DEFAULT_LIMIT, query=""):
    """List or search recent messages by sender/subject only; never changes mail."""
    try:
        limit = int(limit)
    except (TypeError, ValueError):
        return "❌ Email limit valid number hona chahiye."
    try:
        if not 1 <= limit <= DEFAULT_LIMIT:
            return f"❌ Limit 1 se {DEFAULT_LIMIT} ke darmiyan rakhein."
        search_text = str(query).strip()
        matches, fetch_failures = _collect_headers(limit, query)
        if not matches:
            if fetch_failures:
                return (
                    f"⚠️ {fetch_failures} message header(s) fetch nahi ho sake; "
                    "inbox result incomplete hai."
                )
            return "📭 Matching emails nahi mile." if search_text else "📭 Inbox khali hai."

        lines = [
            f"📬 {len(matches)} email(s) — read-only; search sender/subject tak mehdood:"
        ]
        if fetch_failures:
            lines.append(f"⚠️ {fetch_failures} message headers fetch nahi ho sake.")
        for email in matches:
            lines.extend((
                f"#{email['uid']} | {email['subject'][:160]}",
                f"   From: {email['from'][:160]}",
                f"   Date: {email['date'][:100]}",
            ))
        return "\n".join(lines)
    except (imaplib.IMAP4.error, OSError, ValueError) as exc:
        return f"❌ IMAP inbox error: {exc}"


def search_body(query, limit=DEFAULT_LIMIT):
    """Search recent message text locally using bounded, read-only IMAP PEEKs."""
    search_text = str(query or "").strip()
    if not search_text or len(search_text) > 200:
        return "❌ Body search query 1-200 characters ki honi chahiye."
    try:
        limit = int(limit)
    except (TypeError, ValueError):
        return "❌ Email limit valid number hona chahiye."
    if not 1 <= limit <= MAX_BODY_SEARCH_RESULTS:
        return f"❌ Body search limit 1 se {MAX_BODY_SEARCH_RESULTS} ke darmiyan rakhein."

    client = None
    failures = 0
    scanned = 0
    matches = []
    try:
        client = _configured_connection()
        status, data = client.uid("SEARCH", None, "ALL")
        if status != "OK":
            raise imaplib.IMAP4.error("Inbox body search fail hua.")
        uids = data[0].split() if data and data[0] else []
        uids = sorted(uids, key=lambda value: int(value), reverse=True)[
            :MAX_BODY_SEARCH_SCAN
        ]
        needle = search_text.casefold()
        for uid in uids:
            status, headers_data = client.uid(
                "FETCH", uid, "(BODY.PEEK[HEADER])")
            raw_headers = _header_bytes(headers_data) if status == "OK" else b""
            if not raw_headers:
                failures += 1
                continue
            status, body_data = client.uid(
                "FETCH", uid,
                f"(BODY.PEEK[TEXT]<0.{MAX_BODY_BYTES}>)")
            raw_body = _header_bytes(body_data) if status == "OK" else b""
            if not raw_body:
                failures += 1
                continue
            scanned += 1
            message = BytesParser(policy=policy.default).parsebytes(
                raw_headers + b"\r\n" + raw_body)
            body = _extract_text_body(message)[:MAX_BODY_CHARS]
            subject = str(message.get("subject", "(no subject)"))
            sender = str(message.get("from", "(unknown sender)"))
            if needle not in f"{subject}\n{sender}\n{body}".casefold():
                continue

            body_match = re.search(re.escape(search_text), body, re.IGNORECASE)
            position = body_match.start() if body_match else -1
            if position >= 0:
                start = max(0, position - 100)
                end = min(len(body), position + len(search_text) + 140)
                snippet = body[start:end].replace("\r", " ").replace("\n", " ")
                if start:
                    snippet = "…" + snippet
                if end < len(body):
                    snippet += "…"
            else:
                snippet = body[:240].replace("\r", " ").replace("\n", " ")
            matches.append({
                "uid": uid.decode("ascii", "replace"),
                "from": sender,
                "subject": subject,
                "date": str(message.get("date", "(unknown date)")),
                "snippet": snippet[:260],
            })
            if len(matches) >= limit:
                break

        if not matches:
            result = (
                f"📭 '{search_text}' body search mein nahi mila "
                f"(recent {MAX_BODY_SEARCH_SCAN} messages tak scan)."
            )
        else:
            lines = [
                f"🔎 {len(matches)} body match(es) — read-only; "
                f"recent {MAX_BODY_SEARCH_SCAN} messages mein se {scanned} scan huay:"
            ]
            for email in matches:
                lines.extend((
                    f"#{email['uid']} | {email['subject'][:160]}",
                    f"   From: {email['from'][:160]} | {email['date'][:100]}",
                    f"   Match: {email['snippet']}",
                ))
            result = "\n".join(lines)
        if failures:
            result += f"\n⚠️ {failures} message(s) fetch nahi huay; results incomplete ho sakte hain."
        return result
    except (imaplib.IMAP4.error, OSError, ValueError) as exc:
        return f"❌ IMAP body search error: {exc}"
    finally:
        if client is not None:
            try:
                client.logout()
            except (imaplib.IMAP4.error, OSError):
                pass


_TRIAGE_KEYWORDS = {
    "Finance": (
        "invoice", "receipt", "payment", "bill", "expense", "budget",
        "tax", "payroll", "reimbursement", "purchase order", "audit",
    ),
    "Action": (
        "action required", "please review", "please respond", "response needed",
        "follow up", "follow-up", "deadline", "due ", "approval needed",
    ),
    "Urgent": (
        "urgent", "asap", "immediate", "critical", "overdue", "past due",
    ),
}


def _dispatch_alert(alert):
    """Forward a header-only new-email alert to automation listeners."""
    if automation is None:
        return
    try:
        automation.dispatch("email_received", dict(alert))
    except Exception:
        pass


class _InboxWatcher:
    def __init__(self):
        self._lock = threading.RLock()
        self._stop = None
        self._thread = None
        self._interval = None
        self._baseline = set()
        self._alerts = []
        self._last_error = ""
        self._started_at = None

    def start(self, interval=300):
        try:
            interval = int(interval)
        except (TypeError, ValueError):
            return "❌ Watch interval valid number hona chahiye."
        if not 60 <= interval <= 86400:
            return "❌ Interval 60 se 86400 seconds (1 minute se 24 hours) ke darmiyan rakhein."

        with self._lock:
            if self._thread and self._thread.is_alive():
                return "⚠️ Email watch pehle se chal raha hai; 'email watch status' dekhein."

        try:
            headers, failures = _collect_headers(MAX_SCAN)
        except (imaplib.IMAP4.error, OSError, ValueError) as exc:
            return f"❌ Email watch start nahi hua: {exc}"
        if failures:
            return (
                f"❌ Email watch start nahi hua: initial check mein "
                f"{failures} header fetch failure(s); inbox status verify karein."
            )

        stop_event = threading.Event()
        thread = threading.Thread(
            target=self._run,
            args=(stop_event, interval),
            daemon=True,
            name="oktimas-email-watch",
        )
        with self._lock:
            if self._thread and self._thread.is_alive():
                return "⚠️ Email watch pehle se chal raha hai."
            self._baseline = {email["uid"] for email in headers}
            self._alerts = []
            self._last_error = ""
            self._interval = interval
            self._started_at = time.time()
            self._stop = stop_event
            self._thread = thread
            thread.start()
        return (
            f"✅ Read-only email watch shuru — har {interval} seconds mein "
            f"headers check honge. Koi email modify/send nahi hogi. "
            "'email watch status' ya 'email watch stop' use karein."
        )

    def _run(self, stop_event, interval):
        while not stop_event.wait(interval):
            new_alerts = []
            try:
                headers, failures = _collect_headers(MAX_SCAN)
                with self._lock:
                    self._last_error = (
                        f"{failures} header fetch failure(s)" if failures else ""
                    )
                    current_ids = {email["uid"] for email in headers}
                    new_ids = current_ids - self._baseline
                    self._baseline = current_ids
                    for email in reversed(headers):
                        if email["uid"] not in new_ids:
                            continue
                        text = f"{email['subject']} {email['from']}".casefold()
                        categories = [
                            label for label, keywords in _TRIAGE_KEYWORDS.items()
                            if any(keyword in text for keyword in keywords)
                        ] or ["General"]
                        alert = {
                            "uid": email["uid"],
                            "subject": email["subject"][:160],
                            "from": email["from"][:160],
                            "categories": categories,
                            "detected_at": time.time(),
                        }
                        self._alerts.append(alert)
                        new_alerts.append(alert)
                    self._alerts = self._alerts[-20:]
            except Exception as exc:
                with self._lock:
                    self._last_error = f"{type(exc).__name__}: {exc}"[:200]
            for alert in new_alerts:
                _dispatch_alert(alert)
    def stop(self):
        with self._lock:
            if not self._thread or not self._thread.is_alive():
                return "ℹ️ Email watch pehle se band hai."
            self._stop.set()
            thread = self._thread
        thread.join(timeout=2)
        return "🛑 Email watch band kar di." if not thread.is_alive() else (
            "⚠️ Email watcher ko stop signal diya; current IMAP check khatam hone ka intezar hai."
        )

    def status(self):
        with self._lock:
            running = bool(self._thread and self._thread.is_alive())
            interval = self._interval
            alerts = list(self._alerts)
            last_error = self._last_error
        if not running:
            return "📴 Email watch band hai. Shuru karne ke liye: email watch start [interval-seconds]"
        lines = [
            f"📡 Read-only email watch active — interval {interval}s; "
            f"{len(alerts)} new header alert(s).",
            "Mailbox actions disabled: no send, label, archive, or delete.",
        ]
        if last_error:
            lines.append(f"⚠️ Last check issue: {last_error}")
        for alert in alerts:
            lines.append(
                f"#{alert['uid']} [{', '.join(alert['categories'])}] "
                f"{alert['subject']} — {alert['from']}"
            )
        return "\n".join(lines)


_inbox_watcher = _InboxWatcher()


def triage(limit=DEFAULT_LIMIT):
    """Classify recent email headers locally; never reads bodies or changes mail."""
    try:
        limit = int(limit)
    except (TypeError, ValueError):
        return "❌ Email limit valid number hona chahiye."
    try:
        if not 1 <= limit <= DEFAULT_LIMIT:
            return f"❌ Limit 1 se {DEFAULT_LIMIT} ke darmiyan rakhein."
        matches, fetch_failures = _collect_headers(limit)
        if not matches:
            if fetch_failures:
                return (
                    f"⚠️ {fetch_failures} message header(s) fetch nahi ho sake; "
                    "triage incomplete hai."
                )
            return "📭 Inbox khali hai."

        completeness = " (incomplete)" if fetch_failures else ""
        lines = [
            f"📋 Header-only email triage{completeness} — "
            f"{len(matches)} email(s); mailbox unchanged:"
        ]
        if fetch_failures:
            lines.append(f"⚠️ {fetch_failures} message header(s) fetch nahi ho sake.")
        for email in matches:
            text = f"{email['subject']} {email['from']}".casefold()
            categories = [
                label for label, keywords in _TRIAGE_KEYWORDS.items()
                if any(keyword in text for keyword in keywords)
            ] or ["General"]
            lines.append(
                f"#{email['uid']} [{', '.join(categories)}] "
                f"{email['subject'][:140]} — {email['from'][:100]}"
            )
        lines.append(
            "Categories are keyword-based suggestions from sender/subject only; "
            "no email body read, label added, or message changed."
        )
        return "\n".join(lines)
    except (imaplib.IMAP4.error, OSError, ValueError) as exc:
        return f"❌ IMAP email triage error: {exc}"


def inbox_command(text):
    """Handle explicit, read-only inbox, search, and triage commands."""
    parts = text.strip().split(maxsplit=2)
    if len(parts) < 2 or parts[0].casefold() != "email":
        return None
    command = parts[1].casefold()
    if command == "inbox":
        limit = parts[2] if len(parts) == 3 else DEFAULT_LIMIT
        return inbox(limit=limit)
    if command == "read" and len(parts) == 3:
        return read_message(parts[2])
    if command == "search" and len(parts) == 3:
        query = re.sub(r"\s+", " ", parts[2]).strip()
        if not query:
            return "❌ Format: email search <sender ya subject> | email search body <text>"
        if query.casefold().startswith("body "):
            return search_body(query[5:].strip())
        return inbox(query=query)
    if command == "triage":
        limit = parts[2] if len(parts) == 3 else DEFAULT_LIMIT
        return triage(limit=limit)
    if command == "watch":
        watch_action = parts[2].split(maxsplit=1) if len(parts) == 3 else ["status"]
        action = watch_action[0].casefold()
        if action == "start":
            interval = watch_action[1] if len(watch_action) == 2 else 300
            return _inbox_watcher.start(interval)
        if action == "stop" and len(watch_action) == 1:
            return _inbox_watcher.stop()
        if action == "status" and len(watch_action) == 1:
            return _inbox_watcher.status()
        return "❌ Format: email watch start [60-86400] | status | stop"
    return None
