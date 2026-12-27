"""HumanLayer integration tests — OKTIMAS human-in-the-loop approval workflows.

Tests HumanLayer capabilities integrated into OKTIMAS:
- request_approval / check_approval / approve / reject / list_pending
- Memory bridge (add/search via OKTIMAS memory layer)
- Info/discovery metadata

License: Apache-2.0 (compatible with OKTIMAS)
Original: https://github.com/humanlayer/humanlayer
"""
import os
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.humanlayer_integration import (
    is_humanlayer_available,
    humanlayer_get_info,
    request_approval,
    check_approval,
    approve,
    reject,
    list_pending,
    humanlayer_memory_add,
    humanlayer_memory_search,
)


class HumanLayerIntegrationTests(unittest.TestCase):
    """Offline tests — do not require humanlayer SDK to be installed."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        store_patch = patch.dict(os.environ, {
            "OKTIMAS_HUMANLAYER_APPROVALS_FILE": os.path.join(
                self.tmp.name, "humanlayer_approvals.json"
            )
        })
        store_patch.start()
        self.addCleanup(store_patch.stop)

    def test_is_humanlayer_available_returns_bool(self):
        result = is_humanlayer_available()
        self.assertIsInstance(result, bool)

    def test_humanlayer_get_info_structure(self):
        info = humanlayer_get_info()
        self.assertIsInstance(info, dict)
        self.assertEqual(info["name"], "HumanLayer")
        self.assertEqual(info["repo"], "https://github.com/humanlayer/humanlayer")
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertIsInstance(info["available"], bool)
        self.assertIsInstance(info["capabilities"], list)
        self.assertIn("request_approval", info["capabilities"])
        self.assertIn("approve", info["capabilities"])
        self.assertIn("reject", info["capabilities"])

    def test_request_approval_returns_pending(self):
        result = request_approval("agent-1", "send_email", {"to": "test@example.com"})
        self.assertEqual(result["status"], "pending")
        self.assertIn("approval_id", result)
        self.assertEqual(result["agent_id"], "agent-1")
        self.assertEqual(result["action"], "send_email")

    def test_request_approval_surfaces_persistence_failure(self):
        with patch("brain.humanlayer_integration.os.replace",
                   side_effect=PermissionError("blocked")):
            with self.assertRaisesRegex(RuntimeError, "Could not persist"):
                request_approval("agent-1", "send_email")

    def test_check_approval_not_found(self):
        result = check_approval("nonexistent-id")
        self.assertEqual(result["status"], "not_found")

    def test_approve_and_reject_flow(self):
        # Request approval
        result = request_approval("agent-1", "delete_file", {"path": "/tmp/test.txt"})
        approval_id = result["approval_id"]

        # Check pending
        status = check_approval(approval_id)
        self.assertEqual(status["status"], "pending")

        # Approve
        approved = approve(approval_id, decided_by="hassan")
        self.assertEqual(approved["status"], "approved")
        self.assertEqual(approved["decided_by"], "hassan")

        # Verify status changed
        status = check_approval(approval_id)
        self.assertEqual(status["status"], "approved")

    def test_reject_flow(self):
        result = request_approval("agent-2", "buy_item", {"item": "laptop"})
        approval_id = result["approval_id"]

        rejected = reject(approval_id, decided_by="hassan", reason="too expensive")
        self.assertEqual(rejected["status"], "rejected")
        self.assertEqual(rejected["reason"], "too expensive")

        status = check_approval(approval_id)
        self.assertEqual(status["status"], "rejected")

    def test_list_pending(self):
        # Clear any existing by requesting fresh ones
        r1 = request_approval("agent-a", "action_a")
        r2 = request_approval("agent-b", "action_b")
        r3 = request_approval("agent-a", "action_c")

        # Approve one to leave 2 pending
        approve(r1["approval_id"])

        pending = list_pending()
        self.assertGreaterEqual(len(pending), 2)

        # Filter by agent
        pending_a = list_pending(agent_id="agent-a")
        self.assertGreaterEqual(len(pending_a), 1)
        for p in pending_a:
            self.assertEqual(p["agent_id"], "agent-a")

    def test_humanlayer_memory_add_and_search(self):
        # unique text har run par — warna memory dedupe "DUPLICATE" deta hai
        import uuid

        token = uuid.uuid4().hex[:8]
        res = humanlayer_memory_add(f"HumanLayer test entry {token}", namespace="hl_test")
        self.assertIn("MEMORY", res)
        rows = humanlayer_memory_search(f"HumanLayer test entry {token}",
                                        namespace="hl_test", k=2)
        self.assertIsInstance(rows, list)

    def test_all_exported_symbols_callable(self):
        from brain.humanlayer_integration import __all__
        for name in __all__:
            obj = getattr(sys.modules["brain.humanlayer_integration"], name, None)
            self.assertIsNotNone(obj, f"{name} not exported")
            self.assertTrue(callable(obj), f"{name} is not callable")


if __name__ == "__main__":
    unittest.main()