"""Focused tests for the Apache Kafka adapter."""

import unittest
from unittest.mock import Mock, patch

from brain import apache_kafka_integration as kafka


class ApacheKafkaIntegrationTests(unittest.TestCase):
    def test_info_reports_client_and_broker_separately(self):
        info = kafka.apache_kafka_get_info()
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertEqual(info["client_license"], "Apache-2.0")
        self.assertIsNone(info["broker_reachable"])
        self.assertIn("apache_kafka_produce", info["capabilities"])

    def test_publish_requires_explicit_approval(self):
        with patch.object(kafka, "_KafkaProducer") as producer:
            with self.assertRaises(PermissionError):
                kafka.apache_kafka_produce("events", {"hello": "world"})
        producer.assert_not_called()

    def test_missing_optional_client_has_install_guidance(self):
        with patch.object(kafka, "_KafkaProducer", None):
            with self.assertRaisesRegex(RuntimeError, r"pip install \.\[kafka\]"):
                kafka.apache_kafka_list_topics()

    def test_credentials_cannot_be_passed_as_tool_arguments(self):
        with patch.object(kafka, "_KafkaProducer", Mock()):
            with self.assertRaisesRegex(PermissionError, "OS-vault"):
                kafka.apache_kafka_list_topics(
                    client_options={"sasl_plain_password": "test-only"}
                )

    def test_publish_does_not_allow_custom_serializer_override(self):
        with patch.object(kafka, "_KafkaProducer") as producer:
            with self.assertRaisesRegex(ValueError, "cannot override JSON"):
                kafka.apache_kafka_produce(
                    "events",
                    {"hello": "world"},
                    approved=True,
                    client_options={"value_serializer": lambda value: value},
                )
        producer.assert_not_called()

    def test_publish_serializes_json_and_returns_broker_receipt(self):
        receipt = Mock(topic="events", partition=2, offset=19, timestamp=123)
        future = Mock()
        future.get.return_value = receipt
        producer = Mock()
        producer.send.return_value = future

        with patch.object(kafka, "_KafkaProducer", return_value=producer):
            result = kafka.apache_kafka_produce(
                "events",
                {"hello": "world"},
                key="event-19",
                bootstrap_servers="broker:9092",
                approved=True,
            )

        self.assertEqual(result, {
            "topic": "events",
            "partition": 2,
            "offset": 19,
            "timestamp": 123,
        })
        producer.send.assert_called_once_with(
            "events",
            key=b"event-19",
            value=b'{"hello": "world"}',
        )
        producer.close.assert_called_once_with(timeout=10.0)

    def test_consume_is_bounded_and_never_commits_offsets(self):
        record = Mock(
            topic="events",
            partition=1,
            offset=7,
            key=b"event-7",
            value=b'{"ok": true}',
        )
        consumer = Mock()
        consumer.poll.return_value = {object(): [record]}

        with patch.object(kafka, "_KafkaProducer", Mock()), patch.object(
            kafka, "_KafkaConsumer", return_value=consumer
        ) as factory:
            result = kafka.apache_kafka_consume(
                "events",
                bootstrap_servers="broker:9092",
                max_records=1,
                timeout_ms=100,
            )

        self.assertEqual(result, [{
            "topic": "events",
            "partition": 1,
            "offset": 7,
            "key": "event-7",
            "value": {"ok": True},
        }])
        factory.assert_called_once_with(
            "events",
            group_id=None,
            enable_auto_commit=False,
            auto_offset_reset="latest",
            bootstrap_servers="broker:9092",
        )
        consumer.close.assert_called_once_with(autocommit=False)

    def test_topic_listing_sorts_names_and_closes_client(self):
        admin = Mock()
        admin.list_topics.return_value = {"z-events", "a-events"}

        with patch.object(kafka, "_KafkaProducer", Mock()), patch.object(
            kafka, "_KafkaAdminClient", return_value=admin
        ):
            result = kafka.apache_kafka_list_topics("broker:9092")

        self.assertEqual(result, ["a-events", "z-events"])
        admin.close.assert_called_once_with()

    def test_consume_rejects_unbounded_reads_and_commit_overrides(self):
        with self.assertRaisesRegex(ValueError, "between 1 and 1000"):
            kafka.apache_kafka_consume("events", max_records=1001)

        with patch.object(kafka, "_KafkaProducer", Mock()), patch.object(
            kafka, "_KafkaConsumer"
        ) as consumer:
            with self.assertRaisesRegex(ValueError, "cannot override consumer"):
                kafka.apache_kafka_consume(
                    "events",
                    client_options={"enable_auto_commit": True},
                )
        consumer.assert_not_called()

    def test_dispatcher_rejects_unknown_operation(self):
        with self.assertRaisesRegex(ValueError, "op must be"):
            kafka.apache_kafka_tool(op="delete_topic")


if __name__ == "__main__":
    unittest.main()
