"""Real pinned Mailpit test; no external relay, account, or network message."""
from __future__ import annotations

import json
import time
import unittest

from brain import repo131_mailpit as repo131


class Repo131MailpitTests(unittest.TestCase):
    def test_metadata_mit_pinned_binary_and_security(self) -> None:
        info = repo131.info()
        self.assertEqual(info["number"], 131)
        self.assertEqual(info["package_version"], "1.34.1")
        self.assertEqual(info["license"], "MIT")
        self.assertTrue(info["executable_available"])
        self.assertTrue((repo131.ROOT / "LICENSE.mailpit").is_file())
        self.assertEqual(info["bundled_windows_sha256"], "1651E3CE0FB6A4C3DEA7278DA48A07D56BF012F5EEFCB63D510C2E44A4B53CF5")

    def test_real_mailpit_smtp_api_and_stop(self) -> None:
        with repo131.start_mailpit(timeout_seconds=30) as service:
            self.assertTrue(service.status()["running"])
            self.assertTrue(service.base_url.startswith("http://127.0.0.1:"))
            sent = repo131.send_test_message(
                service.service_id,
                from_addr="oktimas@example.invalid",
                to_addrs=["empire@example.invalid"],
                subject="OKTIMAS Mailpit local test",
                text="Roman Urdu + English; no external relay",
                html="<p>Roman Urdu + English; no external relay</p>",
                message_id="<oktimas-repo131@example.invalid>",
            )
            self.assertTrue(sent["ok"], sent)
            self.assertTrue(sent["local_only"])
            messages = None
            for _ in range(20):
                result = repo131.request_mailpit(service.service_id, "GET", "/api/v1/messages?limit=10")
                self.assertTrue(result["ok"], result)
                messages = json.loads(result["body"])
                if messages.get("messages"):
                    break
                time.sleep(0.1)
            self.assertTrue(messages and messages["messages"], messages)
            self.assertEqual(messages["messages"][0]["Subject"], "OKTIMAS Mailpit local test")
            bad = repo131.tool_request(service_id=service.service_id, method="GET", path="https://example.com/")
            self.assertFalse(bad["ok"])
            service_id = service.service_id
        self.assertFalse(repo131.service_status(service_id)["ok"])
        self.assertFalse(service.process.poll() is None)


if __name__ == "__main__":
    unittest.main()
