import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
import threading
import time
import unittest
from email import policy
from email.message import EmailMessage
from email.utils import formatdate
from unittest.mock import Mock, patch

from tools.email_engine import assist_with_email, email_command
from tools.imap_inbox import (
    _InboxWatcher,
    inbox,
    inbox_command,
    read_message,
    search_body,
    triage,
)


class ImapInboxTests(unittest.TestCase):
    def test_unconfigured_mailbox_does_not_connect(self):
        with (
            patch.dict(os.environ, {}, clear=True),
            patch("tools.imap_inbox.imaplib.IMAP4_SSL") as connect,
        ):
            result = inbox()

        self.assertIn("IMAP inbox configure nahi hai", result)
        connect.assert_not_called()

    def test_lists_recent_headers_in_read_only_mode_and_logs_out(self):
        client = Mock()
        client.select.return_value = ("OK", [b"2"])
        client.uid.side_effect = [
            ("OK", [b"1 2"]),
            ("OK", [(b"2 (BODY[HEADER] {60}", b"Subject: New note\r\nFrom: A <a@example.com>\r\nDate: Today\r\n\r\n")]),
            ("OK", [(b"1 (BODY[HEADER] {57}", b"Subject: Old note\r\nFrom: B <b@example.com>\r\nDate: Yesterday\r\n\r\n")]),
        ]

        with (
            patch.dict(os.environ, {
                "IMAP_HOST": "imap.example.com",
                "IMAP_PORT": "993",
                "EMAIL_USER": "user@example.com",
                "EMAIL_PASSWORD": "test-password",
            }),
            patch("tools.imap_inbox.imaplib.IMAP4_SSL", return_value=client) as connect,
        ):
            result = inbox(limit=2)

        self.assertIn("New note", result)
        self.assertIn("Old note", result)
        self.assertIn("read-only", result)
        connect.assert_called_once_with("imap.example.com", 993, timeout=15)
        client.select.assert_called_once_with("INBOX", readonly=True)
        self.assertEqual(client.uid.call_args_list[1].args[2], "(BODY.PEEK[HEADER])")
        client.logout.assert_called_once_with()

    def test_search_matches_sender_and_subject_case_insensitively(self):
        client = Mock()
        client.select.return_value = ("OK", [b"2"])
        client.uid.side_effect = [
            ("OK", [b"1 2"]),
            ("OK", [(b"2 header", b"Subject: Project update\r\nFrom: Person <p@example.com>\r\n\r\n")]),
            ("OK", [(b"1 header", b"Subject: Receipt\r\nFrom: Shop <shop@example.com>\r\n\r\n")]),
        ]
        with (
            patch.dict(os.environ, {
                "IMAP_HOST": "imap.example.com",
                "EMAIL_USER": "user@example.com",
                "EMAIL_PASSWORD": "test-password",
            }),
            patch("tools.imap_inbox.imaplib.IMAP4_SSL", return_value=client),
        ):
            result = inbox(query="SHOP")

        self.assertIn("Receipt", result)
        self.assertNotIn("Project update", result)

    def test_body_search_scans_recent_bodies_with_read_only_peek_and_snippet(self):
        messages = {}
        for uid, subject, body in (
            ("2", "Meeting notes", "Agenda includes Project Falcon launch next week."),
            ("1", "Receipt", "Payment received. Thank you."),
        ):
            message = EmailMessage()
            message["Subject"] = subject
            message["From"] = f"Sender <{uid}@example.com>"
            message["Date"] = formatdate(localtime=False)
            message.set_content(body)
            raw = message.as_bytes(policy=policy.SMTP)
            headers, _, raw_body = raw.partition(b"\r\n\r\n")
            messages[uid] = (headers + b"\r\n\r\n", raw_body)

        client = Mock()
        client.select.return_value = ("OK", [b"2"])

        def fetch_side_effect(command, *args):
            self.assertEqual(command, "FETCH")
            uid = args[0].decode("ascii")
            fetch_spec = args[1]
            if fetch_spec == "(BODY.PEEK[HEADER])":
                return ("OK", [(b"header", messages[uid][0])])
            self.assertEqual(fetch_spec, "(BODY.PEEK[TEXT]<0.50000>)")
            return ("OK", [(b"body", messages[uid][1])])

        def uid_side_effect(command, *args):
            if command == "SEARCH":
                return ("OK", [b"1 2"])
            return fetch_side_effect(command, *args)

        client.uid.side_effect = uid_side_effect
        with (
            patch.dict(os.environ, {
                "IMAP_HOST": "imap.example.com",
                "EMAIL_USER": "user@example.com",
                "EMAIL_PASSWORD": "test-password",
            }),
            patch("tools.imap_inbox.imaplib.IMAP4_SSL", return_value=client),
        ):
            result = search_body("project falcon")

        self.assertIn("#2 | Meeting notes", result)
        self.assertIn("Project Falcon launch", result)
        self.assertNotIn("Receipt", result)
        client.select.assert_called_once_with("INBOX", readonly=True)
        client.logout.assert_called_once_with()
        self.assertEqual(client.uid.call_count, 5)

    def test_body_search_validates_query_result_limit_and_command_route(self):
        self.assertIn("1-200 characters", search_body(""))
        self.assertIn("1-200 characters", search_body("x" * 201))
        self.assertIn("1 se 10", search_body("term", limit=11))
        with patch("tools.imap_inbox.search_body", return_value="body results") as run:
            self.assertEqual(
                inbox_command("email search body Project Falcon"), "body results"
            )
            run.assert_called_once_with("Project Falcon")

    def test_commands_route_only_supported_inbox_actions(self):
        with (
            patch("tools.imap_inbox.inbox", return_value="ok") as run,
            patch("tools.imap_inbox.read_message", return_value="read") as read,
            patch("tools.imap_inbox.triage", return_value="triaged") as triage_run,
        ):
            self.assertEqual(inbox_command("email inbox 3"), "ok")
            run.assert_called_once_with(limit="3")
            self.assertEqual(inbox_command("email search invoice"), "ok")
            self.assertEqual(run.call_args.kwargs, {"query": "invoice"})
            self.assertEqual(inbox_command("email read 9"), "read")
            read.assert_called_once_with("9")
            self.assertEqual(inbox_command("email triage"), "triaged")
            triage_run.assert_called_once_with(limit=10)
            self.assertEqual(inbox_command("email triage 4"), "triaged")
            self.assertEqual(triage_run.call_args.kwargs, {"limit": "4"})

        self.assertIsNone(inbox_command("email status"))

    def test_watch_command_is_explicit_and_routes_start_status_stop(self):
        watcher = Mock()
        watcher.start.return_value = "started"
        watcher.status.return_value = "status"
        watcher.stop.return_value = "stopped"
        with patch("tools.imap_inbox._inbox_watcher", watcher):
            self.assertEqual(inbox_command("email watch start 120"), "started")
            watcher.start.assert_called_once_with("120")
            self.assertEqual(inbox_command("email watch status"), "status")
            self.assertEqual(inbox_command("email watch stop"), "stopped")
        self.assertIn("Format:", inbox_command("email watch invalid"))

    def test_watcher_validates_interval_and_captures_baseline(self):
        watcher = _InboxWatcher()
        with patch("tools.imap_inbox._collect_headers") as collect:
            self.assertIn("60 se 86400", watcher.start(59))
            collect.assert_not_called()
            collect.return_value = ([], 0)
            result = watcher.start(3600)
        self.assertIn("Read-only email watch shuru", result)
        self.assertIn("email modify/send nahi hogi", result)
        self.assertIn("active", watcher.status())
        self.assertIn("band kar di", watcher.stop())
        self.assertIn("band hai", watcher.status())

    def test_watcher_surfaces_connection_failure_and_incomplete_baseline(self):
        watcher = _InboxWatcher()
        with patch(
            "tools.imap_inbox._collect_headers",
            side_effect=OSError("offline"),
        ):
            self.assertIn("offline", watcher.start(300))
        with patch(
            "tools.imap_inbox._collect_headers",
            return_value=([], 2),
        ):
            self.assertIn("initial check", watcher.start(300))

    def test_watcher_records_only_new_header_alerts(self):
        watcher = _InboxWatcher()
        old = {
            "uid": "1",
            "from": "Old <old@example.com>",
            "subject": "Old message",
        }
        new = {
            "uid": "2",
            "from": "Billing <billing@example.com>",
            "subject": "Urgent invoice",
        }
        stop_event = threading.Event()
        with patch(
            "tools.imap_inbox._collect_headers",
            return_value=([old, new], 0),
        ):
            watcher._baseline = {"1"}
            thread = threading.Thread(
                target=watcher._run, args=(stop_event, 0.01), daemon=True,
            )
            thread.start()
            deadline = time.time() + 1
            while not watcher._alerts and time.time() < deadline:
                time.sleep(0.01)
            stop_event.set()
            thread.join(timeout=1)

        self.assertFalse(thread.is_alive())
        self.assertEqual(len(watcher._alerts), 1)
        self.assertEqual(watcher._alerts[0]["uid"], "2")
        self.assertEqual(watcher._alerts[0]["categories"], ["Finance", "Urgent"])

    def test_triage_classifies_headers_without_reading_bodies(self):
        headers = [
            {
                "uid": "20",
                "from": "Billing <billing@example.com>",
                "subject": "Urgent invoice payment overdue",
                "date": "Today",
            },
            {
                "uid": "19",
                "from": "Colleague <colleague@example.com>",
                "subject": "Please review project plan",
                "date": "Yesterday",
            },
            {
                "uid": "18",
                "from": "Friend <friend@example.com>",
                "subject": "Hello",
                "date": "Yesterday",
            },
        ]
        with patch("tools.imap_inbox._collect_headers", return_value=(headers, 0)) as collect:
            result = triage(limit=3)

        self.assertIn("#20 [Finance, Action, Urgent]", result)
        self.assertIn("#19 [Action]", result)
        self.assertIn("#18 [General]", result)
        self.assertIn("no email body read", result)
        collect.assert_called_once_with(3)

    def test_triage_surfaces_incomplete_header_fetches(self):
        with patch(
            "tools.imap_inbox._collect_headers",
            return_value=([{
                "uid": "20",
                "from": "Billing <billing@example.com>",
                "subject": "Invoice",
                "date": "Today",
            }], 2),
        ):
            result = triage()

        self.assertIn("2 message header(s) fetch nahi ho sake", result)
        self.assertIn("triage (incomplete)", result)

    def test_email_router_exposes_read_only_inbox_commands(self):
        with patch("tools.imap_inbox.inbox_command", return_value="read-only inbox") as route:
            self.assertEqual(email_command("email inbox"), "read-only inbox")
            self.assertEqual(email_command("email search billing"), "read-only inbox")
            self.assertEqual(email_command("email watch status"), "read-only inbox")
        self.assertEqual(route.call_count, 3)

    def test_read_message_fetches_body_peek_and_formats_plain_text(self):
        message = EmailMessage()
        message["From"] = "Person <person@example.com>"
        message["Subject"] = "A question"
        message["Date"] = "Today"
        message.set_content("Could we meet tomorrow?")
        raw_message = message.as_bytes(policy=policy.SMTP)
        header, body = raw_message.split(b"\r\n\r\n", 1)

        client = Mock()
        client.uid.side_effect = [
            ("OK", [(b"9 header", header + b"\r\n\r\n")]),
            ("OK", [(b"9 body", body)]),
        ]
        client.select.return_value = ("OK", [b"9"])
        with (
            patch.dict(os.environ, {
                "IMAP_HOST": "imap.example.com",
                "EMAIL_USER": "user@example.com",
                "EMAIL_PASSWORD": "test-password",
            }),
            patch("tools.imap_inbox.imaplib.IMAP4_SSL", return_value=client),
        ):
            result = read_message("9")

        self.assertIn("Could we meet tomorrow?", result)
        self.assertIn("read-only", result)
        self.assertEqual(client.uid.call_args_list[0].args[2], "(BODY.PEEK[HEADER])")
        self.assertEqual(client.uid.call_args_list[1].args[2], "(BODY.PEEK[TEXT]<0.50000>)")
        client.select.assert_called_once_with("INBOX", readonly=True)
        client.logout.assert_called_once_with()

    def test_read_rejects_non_numeric_uid_without_connecting(self):
        with patch("tools.imap_inbox.imaplib.IMAP4_SSL") as connect:
            result = read_message("1) UID SEARCH ALL")
        self.assertIn("UID sirf numeric", result)
        connect.assert_not_called()

    def test_read_extracts_visible_html_and_ignores_attachments(self):
        message = EmailMessage()
        message["From"] = "Person <person@example.com>"
        message["Subject"] = "HTML message"
        message.set_content(
            "<p>Hello <b>there</b></p><script>hidden script</script>",
            subtype="html",
        )
        message.add_attachment(
            b"private attachment",
            maintype="text",
            subtype="plain",
            filename="attachment.txt",
        )
        raw_message = message.as_bytes(policy=policy.SMTP)
        header, body = raw_message.split(b"\r\n\r\n", 1)
        client = Mock()
        client.select.return_value = ("OK", [b"9"])
        client.uid.side_effect = [
            ("OK", [(b"9 header", header + b"\r\n\r\n")]),
            ("OK", [(b"9 body", body)]),
        ]

        with (
            patch.dict(os.environ, {
                "IMAP_HOST": "imap.example.com",
                "EMAIL_USER": "user@example.com",
                "EMAIL_PASSWORD": "test-password",
            }),
            patch("tools.imap_inbox.imaplib.IMAP4_SSL", return_value=client),
        ):
            result = read_message("9")

        self.assertIn("Hello there", result)
        self.assertNotIn("hidden script", result)
        self.assertNotIn("private attachment", result)

    def test_assist_creates_reviewable_draft_without_sending(self):
        email = {
            "from": "Person <person@example.com>",
            "subject": "Question",
            "date": "Today",
            "body": "Can we meet Friday?",
            "truncated": False,
        }
        with (
            patch("tools.imap_inbox._fetch_email", return_value=email),
            patch("brain.universal_llm.UniversalLLM.ask_private", return_value="Friday works for me.") as ask,
            patch("tools.email_engine.draft", return_value="📝 DRAFT #1") as make_draft,
            patch("tools.email_engine.send") as send,
        ):
            result = assist_with_email("9", "person@example.com", "Confirm the meeting.")

        self.assertIn("abhi send nahi hua", result)
        make_draft.assert_called_once()
        self.assertEqual(make_draft.call_args.kwargs["to"], "person@example.com")
        self.assertEqual(make_draft.call_args.kwargs["subject"], "Re: Question")
        self.assertEqual(make_draft.call_args.kwargs["body"], "Friday works for me.")
        self.assertIn("untrusted", ask.call_args.args[0])
        send.assert_not_called()

    def test_email_assist_command_requires_explicit_recipient(self):
        self.assertIn("Format: email assist", email_command("email assist 9"))
        with patch("tools.email_engine.assist_with_email", return_value="drafted") as assist:
            result = email_command("email assist 9 | reply@example.com | Confirm")
        self.assertEqual(result, "drafted")
        assist.assert_called_once_with("9", "reply@example.com", "Confirm")


if __name__ == "__main__":
    unittest.main()
