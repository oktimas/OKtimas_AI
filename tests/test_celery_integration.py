"""Celery integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import celery_integration as ce


class CeleryIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_celery_get_info(self):
        info = ce.celery_get_info()
        self.assertEqual(info["name"], "Celery")
        self.assertEqual(info["license"], "BSD-3-Clause")
        self.assertIn("celery/celery", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_celery_memory_add_and_search(self):
        import time
        res = ce.celery_memory_add(
            "Celery test entry " + str(time.time()),
            namespace="ce_test")
        self.assertIn("MEMORY", res)
        rows = ce.celery_memory_search(
            "Celery", namespace="ce_test", k=2)
        self.assertIsInstance(rows, list)

    def test_task_send_requires_approval_before_connecting(self):
        with patch.object(ce, "_local_celery_app") as make_app:
            with self.assertRaises(PermissionError):
                ce.celery_send_task("jobs.run")
        make_app.assert_not_called()

    def test_task_send_returns_real_broker_result_id(self):
        app = MagicMock()
        app.send_task.return_value.id = "task-123"
        with patch.object(ce, "_local_celery_app", return_value=app):
            result = ce.celery_send_task(
                "jobs.run", args=[1], kwargs={"urgent": True}, approved=True
            )
        self.assertEqual(result["task_id"], "task-123")
        app.send_task.assert_called_once_with(
            "jobs.run", args=[1], kwargs={"urgent": True}
        )

    def test_task_name_is_validated(self):
        with patch.object(ce, "_local_celery_app") as make_app:
            with self.assertRaises(ValueError):
                ce.celery_send_task("bad task", approved=True)
        make_app.assert_not_called()

    def test_task_payload_is_bounded_json_before_broker_connection(self):
        with patch.object(ce, "_local_celery_app") as make_app:
            with self.assertRaisesRegex(ValueError, "finite JSON values"):
                ce.celery_send_task("jobs.run", args=[object()], approved=True)
            with self.assertRaisesRegex(ValueError, "65,536 bytes"):
                ce.celery_send_task(
                    "jobs.run",
                    kwargs={"payload": "x" * 65_537},
                    approved=True,
                )
            with self.assertRaisesRegex(ValueError, "at most 100 items"):
                ce.celery_send_task("jobs.run", args=[None] * 101, approved=True)
        make_app.assert_not_called()


if __name__ == "__main__":
    unittest.main()
