"""Tests for the Redpanda Kafka-protocol adapter."""

import unittest
from unittest.mock import patch

from brain import redpanda_integration as redpanda


class RedpandaIntegrationTests(unittest.TestCase):
    def test_info_documents_license_and_non_vendored_adapter(self):
        info = redpanda.redpanda_get_info()
        self.assertEqual(info["repo_license"], "Redpanda Community Edition License (custom)")
        self.assertFalse(info["compatible_for_vendoring"])
        self.assertFalse(info["source_code_copied"])
        self.assertTrue(info["repository_archived"])

    def test_tool_reuses_kafka_adapter_and_redpanda_bootstrap_setting(self):
        with patch.dict(
            "os.environ",
            {"OKTIMAS_REDPANDA_BOOTSTRAP_SERVERS": "redpanda:9092"},
        ), patch.object(
            redpanda, "apache_kafka_tool", return_value=["events"]
        ) as kafka_tool:
            result = redpanda.redpanda_tool(op="list_topics")

        self.assertEqual(result, ["events"])
        self.assertEqual(
            kafka_tool.call_args.kwargs["bootstrap_servers"],
            "redpanda:9092",
        )


if __name__ == "__main__":
    unittest.main()
