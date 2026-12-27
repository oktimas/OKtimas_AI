import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.skill_packs import automation, email_intel
from tools import imap_inbox


class TestFinanceExtraction(unittest.TestCase):

    def test_expense_receipt(self):
        result = email_intel.analyze_email(
            subject="Your Amazon order receipt",
            sender="Amazon <no-reply@amazon.com>",
            body=("Order #112-3344556 total $45.99 was charged on 2026-10-12. "
                  "Thanks for your purchase."),
        )
        finance = result["finance"]
        self.assertTrue(finance["is_financial"])
        self.assertEqual(finance["type"], "expense")
        self.assertAlmostEqual(finance["amount"], 45.99)
        self.assertEqual(finance["currency"], "USD")
        self.assertEqual(finance["category"], "Shopping")
        self.assertEqual(finance["reference"], "112-3344556")
        self.assertEqual(finance["date"], "2026-10-12")
        self.assertEqual(finance["merchant"], "Amazon")
        self.assertIn("Finance", result["labels"])

    def test_income_payment(self):
        result = email_intel.analyze_email(
            subject="Payment received",
            sender="Acme Billing <billing@acme.example>",
            body=("You received a payment of USD 1,250.00 from Acme on "
                  "October 20, 2026."),
        )
        finance = result["finance"]
        self.assertTrue(finance["is_financial"])
        self.assertEqual(finance["type"], "income")
        self.assertAlmostEqual(finance["amount"], 1250.0)
        self.assertEqual(finance["date"], "2026-10-20")
        self.assertEqual(finance["category"], "")

    def test_plain_email_is_not_financial(self):
        result = email_intel.analyze_email(
            subject="Lunch tomorrow?",
            sender="friend@example.com",
            body="Are you free for lunch at 1pm? Let me know.",
        )
        self.assertFalse(result["finance"]["is_financial"])
        self.assertEqual(result["labels"], ["General"])
        self.assertEqual(result["summary"], "No notable signals")

    def test_pkr_symbol_amount(self):
        result = email_intel.analyze_email(
            subject="Invoice INV-2026-77",
            body="Amount due: Rs. 4,500 for internet services.",
        )
        finance = result["finance"]
        self.assertTrue(finance["is_financial"])
        self.assertAlmostEqual(finance["amount"], 4500.0)
        self.assertEqual(finance["currency"], "PKR")
        self.assertEqual(finance["category"], "Utilities")


class TestTodoExtraction(unittest.TestCase):

    def test_deadline_todo(self):
        result = email_intel.analyze_email(
            subject="Contract review",
            body=("Action required: please review the attached contract and "
                  "submit it by 2026-10-30."),
        )
        self.assertEqual(len(result["todos"]), 1)
        todo = result["todos"][0]
        self.assertIn("review", todo["title"].casefold())
        self.assertEqual(todo["due"], "2026-10-30")
        self.assertEqual(todo["priority"], "medium")
        self.assertIn("Action", result["labels"])

    def test_urgent_todo_priority(self):
        result = email_intel.analyze_email(
            subject="URGENT: please respond",
            body="URGENT: please respond to this approval request tomorrow.",
        )
        self.assertEqual(result["todos"][0]["priority"], "high")
        self.assertTrue(result["todos"][0]["due"])
        self.assertEqual(result["urgency"]["level"], "high")


class TestPackageAndSignals(unittest.TestCase):

    def test_ups_package(self):
        result = email_intel.analyze_email(
            subject="Your UPS package is out for delivery",
            body=("Tracking number 1Z999AA10123456784. "
                  "Your package is out for delivery today."),
        )
        package = result["package"]
        self.assertTrue(package["is_package"])
        self.assertEqual(package["carrier"], "UPS")
        self.assertEqual(package["tracking_number"], "1Z999AA10123456784")
        self.assertEqual(package["status"], "out_for_delivery")
        self.assertIn("Package", result["labels"])

    def test_newsletter(self):
        result = email_intel.analyze_email(
            subject="Weekly digest: 5 tips",
            sender="Deals <newsletter@shop.example>",
            body=("You are receiving this newsletter. Unsubscribe | "
                  "View in browser. 20% off sale ends soon."),
        )
        self.assertTrue(result["newsletter"]["is_newsletter"])
        self.assertIn("Newsletter", result["labels"])
        self.assertFalse(result["finance"]["is_financial"])

    def test_phishing_signals(self):
        result = email_intel.analyze_email(
            subject="URGENT: Verify your account now",
            body=("Your account is suspended. Click here to confirm your "
                  "identity within 24 hours: http://192.168.1.10/login. "
                  "Download and run invoice.exe"),
        )
        self.assertTrue(result["phishing"]["is_suspicious"])
        self.assertGreaterEqual(result["phishing"]["score"], 40)
        self.assertIn("Security", result["labels"])
        self.assertIn("dangerous attachment type", result["phishing"]["signals"])

    def test_batch_summary(self):
        analyses = email_intel.analyze_batch([
            {"subject": "Receipt", "sender": "Shop <a@shop.example>",
             "body": "Total $10.00 charged for your order.", "id": "m1"},
            {"subject": "Hi", "sender": "b@example.com", "body": "Just saying hi."},
        ])
        summary = email_intel.summarize_batch(analyses)
        self.assertEqual(summary["count"], 2)
        self.assertAlmostEqual(summary["expense_total"], 10.0)
        self.assertEqual(summary["labels"].get("Finance"), 1)

    def test_empty_input_never_crashes(self):
        result = email_intel.analyze_email("", "", "", "", "")
        self.assertEqual(result["labels"], ["General"])
        self.assertFalse(result["finance"]["is_financial"])


class TestFinanceStore(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "finance.json")
        self.patch = mock.patch.dict(
            os.environ, {"OKTIMAS_EMAIL_FINANCE_STORE": self.path})
        self.patch.start()

    def tearDown(self):
        self.patch.stop()
        self.tmp.cleanup()

    def test_record_and_idempotency(self):
        kwargs = dict(
            subject="Receipt", sender="Shop <a@shop.example>",
            body="Total $25.50 charged on 2026-10-05 for your order.",
            message_id="msg-1",
        )
        first = email_intel.record_email(**kwargs)
        self.assertTrue(first["added"])
        self.assertEqual(first["dashboard"]["totals"]["expenses"], 25.5)

        second = email_intel.record_email(**kwargs)
        self.assertFalse(second["added"])
        self.assertEqual(second["reason"], "duplicate")

        state = email_intel.load_finance()
        self.assertEqual(len(state["expenses"]), 1)
        self.assertEqual(state["monthlyTotals"]["2026-10"]["expenses"], 25.5)
        self.assertEqual(state["monthlyTotals"]["2026-10"]["net"], -25.5)
        self.assertEqual(state["categories"]["Shopping"]["count"], 1)

    def test_income_and_expense_totals(self):
        email_intel.record_email(
            subject="Payment received", body="You received USD 100.00 on 2026-10-01.",
            message_id="in-1")
        email_intel.record_email(
            subject="Bill", body="Your payment of $40.00 was charged on 2026-10-02.",
            message_id="out-1")
        dashboard = email_intel.finance_dashboard()
        self.assertEqual(dashboard["totals"]["income"], 100.0)
        self.assertEqual(dashboard["totals"]["expenses"], 40.0)
        self.assertEqual(dashboard["totals"]["net"], 60.0)
        text = email_intel.render_finance()
        self.assertIn("FINANCE DASHBOARD", text)
        self.assertIn("net 60.00", text)


class TestAutomationHandlers(unittest.TestCase):

    def test_email_search_is_read_only(self):
        handlers = automation._default_handlers()
        with mock.patch("tools.imap_inbox.inbox",
                        return_value="SEARCH RESULT") as fake:
            result = handlers["email_search"](query="invoice", limit=99)
        self.assertEqual(result, "SEARCH RESULT")
        fake.assert_called_once_with(limit=10, query="invoice")

    def test_mailbox_mutations_are_blocked(self):
        handlers = automation._default_handlers()
        for op in ("email_archive", "email_label", "email_star"):
            result = handlers[op](name="x")
            self.assertIn("blocked", result.casefold())
            self.assertIn("read-only", result.casefold())


class _FakeStop:
    def __init__(self):
        self.calls = 0

    def wait(self, _interval):
        self.calls += 1
        return self.calls > 1


class TestWatcherDispatch(unittest.TestCase):

    def _alert_email(self):
        return {"uid": "42", "subject": "Invoice due", "from": "a@shop.example",
                "date": "Mon, 27 Oct 2026 10:00:00 +0000"}

    def test_new_email_dispatches_event(self):
        captured = []
        watcher = imap_inbox._InboxWatcher()
        with mock.patch.object(imap_inbox, "_collect_headers",
                               return_value=([self._alert_email()], 0)):
            with mock.patch.object(automation, "dispatch",
                                   side_effect=lambda event, payload: captured.append(
                                       (event, payload))):
                watcher._run(_FakeStop(), 1)
        self.assertEqual(len(captured), 1)
        event, payload = captured[0]
        self.assertEqual(event, "email_received")
        self.assertEqual(payload["uid"], "42")
        self.assertIn("Finance", payload["categories"])
        self.assertNotIn("body", payload)

    def test_dispatch_failure_does_not_break_watcher(self):
        watcher = imap_inbox._InboxWatcher()
        with mock.patch.object(imap_inbox, "_collect_headers",
                               return_value=([self._alert_email()], 0)):
            with mock.patch.object(automation, "dispatch",
                                   side_effect=RuntimeError("boom")):
                watcher._run(_FakeStop(), 1)
        self.assertIn("band hai", watcher.status())


class TestToolWiring(unittest.TestCase):

    def test_registry_analyze(self):
        from brain.tool_registry import run_tool
        raw = run_tool("email_intel", op="analyze", subject="Receipt",
                       body="Total $12.00 charged for your order.")
        data = json.loads(raw)
        self.assertAlmostEqual(data["finance"]["amount"], 12.0)
        self.assertEqual(data["labels"][0], "Finance")

    def test_registry_bad_op(self):
        from brain.tool_registry import run_tool
        self.assertIn("❌", run_tool("email_intel", op="nonsense"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
