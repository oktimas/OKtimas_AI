import unittest
from unittest.mock import MagicMock, patch

from brain import rabbitmq_integration as rabbitmq


class RabbitMQIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.connection = MagicMock()
        self.connection.is_open = True
        self.channel = self.connection.channel.return_value

    def test_info_does_not_claim_broker_reachability(self):
        with patch.object(rabbitmq, "pika", MagicMock()):
            info = rabbitmq.rabbitmq_get_info()
        self.assertTrue(info["available"])
        self.assertIsNone(info["broker_reachable"])
        self.assertEqual(info["server_license"], "MPL-2.0")

    def test_publish_requires_approval_before_connecting(self):
        with patch.object(rabbitmq, "_open_connection") as open_connection:
            with self.assertRaises(PermissionError):
                rabbitmq.rabbitmq_publish("events", "created", {"id": 1})
        open_connection.assert_not_called()

    def test_publish_uses_confirmation_persistent_json_and_closes(self):
        fake_pika = MagicMock()
        fake_pika.BasicProperties.return_value = object()
        self.channel.basic_publish.return_value = True

        with (
            patch.object(rabbitmq, "pika", fake_pika),
            patch.object(rabbitmq, "_open_connection", return_value=self.connection),
        ):
            result = rabbitmq.rabbitmq_publish(
                "events", "created", {"id": 1}, approved=True
            )

        self.assertTrue(result["published"])
        self.channel.confirm_delivery.assert_called_once_with()
        publish_args = self.channel.basic_publish.call_args.kwargs
        self.assertEqual(publish_args["body"], b'{"id":1}')
        self.assertTrue(publish_args["mandatory"])
        self.assertEqual(publish_args["properties"], fake_pika.BasicProperties.return_value)
        self.connection.close.assert_called_once_with()

    def test_publish_fails_if_broker_does_not_confirm(self):
        fake_pika = MagicMock()
        self.channel.basic_publish.return_value = False

        with (
            patch.object(rabbitmq, "pika", fake_pika),
            patch.object(rabbitmq, "_open_connection", return_value=self.connection),
        ):
            with self.assertRaisesRegex(RuntimeError, "did not confirm"):
                rabbitmq.rabbitmq_publish(
                    "events", "created", "payload", approved=True
                )
        self.connection.close.assert_called_once_with()

    def test_publish_rejects_oversized_payload_before_connecting(self):
        with patch.object(rabbitmq, "_open_connection") as open_connection:
            with self.assertRaisesRegex(ValueError, "byte limit"):
                rabbitmq.rabbitmq_publish(
                    "events",
                    "created",
                    "x" * (rabbitmq._MAX_MESSAGE_BYTES + 1),
                    approved=True,
                )
        open_connection.assert_not_called()

    def test_consume_is_bounded_and_leaves_messages_unacknowledged_by_default(self):
        method = MagicMock(delivery_tag=42, redelivered=False)
        self.channel.basic_get.return_value = (method, MagicMock(), b'{"task":1}')

        with patch.object(rabbitmq, "_open_connection", return_value=self.connection):
            result = rabbitmq.rabbitmq_consume("jobs", max_messages=1, timeout=1)

        self.assertEqual(result["messages"][0]["body"], {"task": 1})
        self.assertFalse(result["acknowledged"])
        self.channel.basic_get.assert_called_once_with(queue="jobs", auto_ack=False)
        self.channel.basic_ack.assert_not_called()
        self.connection.close.assert_called_once_with()

    def test_acknowledgement_requires_approval(self):
        with patch.object(rabbitmq, "_open_connection") as open_connection:
            with self.assertRaises(PermissionError):
                rabbitmq.rabbitmq_consume(
                    "jobs", acknowledge=True, approved=False
                )
        open_connection.assert_not_called()

    def test_approved_acknowledgement_acknowledges_message(self):
        method = MagicMock(delivery_tag=7, redelivered=True)
        self.channel.basic_get.return_value = (method, MagicMock(), b"job")
        with patch.object(rabbitmq, "_open_connection", return_value=self.connection):
            result = rabbitmq.rabbitmq_consume(
                "jobs", max_messages=1, acknowledge=True, approved=True
            )
        self.assertTrue(result["acknowledged"])
        self.channel.basic_ack.assert_called_once_with(delivery_tag=7)

    def test_remote_connection_and_credential_overrides_are_blocked(self):
        with self.assertRaises(PermissionError):
            rabbitmq._validate_connection_args(
                "broker.example", 5672, "/", 5, None
            )
        with self.assertRaises(ValueError):
            rabbitmq._validate_connection_args(
                "localhost", 5672, "/", 5, {"credentials": object()}
            )

    def test_tool_dispatch_defaults_to_info(self):
        with patch.object(rabbitmq, "rabbitmq_get_info", return_value={"available": True}):
            self.assertEqual(rabbitmq.rabbitmq_tool(), {"available": True})


if __name__ == "__main__":
    unittest.main()
