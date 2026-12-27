"""Focused tests for NATS Core and JetStream operations."""

import unittest
from unittest.mock import AsyncMock, Mock, patch

from brain import nats_integration as nats


class NatsIntegrationTests(unittest.IsolatedAsyncioTestCase):
    def test_info_reports_client_and_server_separately(self):
        info = nats.nats_get_info()
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertEqual(info["client_license"], "Apache-2.0")
        self.assertIsNone(info["server_reachable"])
        self.assertIn("nats_jetstream_fetch", info["capabilities"])

    async def test_publish_requires_approval_before_connecting(self):
        connect = AsyncMock()
        with patch.object(nats, "_nats_connect", connect):
            with self.assertRaises(PermissionError):
                await nats.nats_core_publish("events.created", {"id": 1})
        connect.assert_not_awaited()

    async def test_missing_optional_client_has_install_guidance(self):
        with patch.object(nats, "_nats_connect", None):
            with self.assertRaisesRegex(RuntimeError, r"pip install \.\[nats\]"):
                await nats.connect_nats()

    async def test_core_publish_json_encodes_and_flushes(self):
        client = Mock()
        client.publish = AsyncMock()
        client.flush = AsyncMock()
        client.close = AsyncMock()
        connect = AsyncMock(return_value=client)

        with patch.object(nats, "_nats_connect", connect):
            result = await nats.nats_core_publish(
                "events.created",
                {"id": 1},
                servers="nats://localhost:4222",
                approved=True,
            )

        self.assertEqual(
            result,
            {"published": True, "subject": "events.created", "bytes": 9},
        )
        connect.assert_awaited_once_with(
            servers=["nats://localhost:4222"]
        )
        client.publish.assert_awaited_once_with(
            "events.created", b'{"id": 1}'
        )
        client.flush.assert_awaited_once_with(timeout=5.0)
        client.close.assert_awaited_once()

    async def test_request_requires_approval(self):
        with self.assertRaises(PermissionError):
            await nats.nats_request("agent.ask", {"question": "status"})

    async def test_request_reply_decodes_json_response(self):
        reply = Mock(
            subject="agent.reply",
            reply="",
            data=b'{"answer": "ready"}',
        )
        client = Mock()
        client.request = AsyncMock(return_value=reply)
        client.close = AsyncMock()
        with patch.object(nats, "_nats_connect", AsyncMock(return_value=client)):
            result = await nats.nats_request(
                "agent.ask",
                {"question": "status"},
                approved=True,
            )

        self.assertEqual(result["value"], {"answer": "ready"})
        client.close.assert_awaited_once()

    async def test_subscribe_times_out_cleanly_and_unsubscribes(self):
        message = Mock(
            subject="events.created",
            reply="",
            data=b'{"id": 1}',
        )
        subscription = Mock()
        subscription.next_msg = AsyncMock(
            side_effect=[message, nats._NatsTimeoutError("timeout")]
        )
        subscription.unsubscribe = AsyncMock()
        client = Mock()
        client.subscribe = AsyncMock(return_value=subscription)
        client.close = AsyncMock()
        with patch.object(nats, "_nats_connect", AsyncMock(return_value=client)):
            result = await nats.nats_subscribe(
                "events.created", max_messages=2, timeout=0.1
            )

        self.assertEqual(result[0]["value"], {"id": 1})
        subscription.unsubscribe.assert_awaited_once()
        client.close.assert_awaited_once()

    async def test_jetstream_publish_requires_approval(self):
        with self.assertRaises(PermissionError):
            await nats.nats_jetstream_publish(
                "events.created", {"id": 1}
            )

    async def test_jetstream_fetch_acknowledges_only_when_requested(self):
        message = Mock(
            subject="events.created",
            data=b'{"id": 1}',
        )
        message.ack = AsyncMock()
        subscription = Mock()
        subscription.fetch = AsyncMock(return_value=[message])
        jetstream = Mock()
        jetstream.pull_subscribe = AsyncMock(return_value=subscription)
        client = Mock()
        client.jetstream.return_value = jetstream
        client.close = AsyncMock()
        with patch.object(nats, "_nats_connect", AsyncMock(return_value=client)):
            result = await nats.nats_jetstream_fetch(
                "events.created",
                "oktimas-worker",
                acknowledge=True,
                approved=True,
            )

        self.assertTrue(result["messages"][0]["acknowledged"])
        message.ack.assert_awaited_once()
        subscription.fetch.assert_awaited_once_with(10, timeout=2.0)
        client.close.assert_awaited_once()

    async def test_jetstream_fetch_leaves_messages_unacked_by_default(self):
        message = Mock(subject="events.created", data=b'{"id": 2}')
        message.ack = AsyncMock()
        subscription = Mock()
        subscription.fetch = AsyncMock(return_value=[message])
        jetstream = Mock()
        jetstream.pull_subscribe = AsyncMock(return_value=subscription)
        client = Mock()
        client.jetstream.return_value = jetstream
        client.close = AsyncMock()
        with patch.object(nats, "_nats_connect", AsyncMock(return_value=client)):
            result = await nats.nats_jetstream_fetch(
                "events.created", "oktimas-worker", approved=True
            )

        self.assertFalse(result["messages"][0]["acknowledged"])
        message.ack.assert_not_awaited()

    async def test_connection_rejects_credentials_in_arguments_and_urls(self):
        with patch.object(nats, "_nats_connect", AsyncMock()):
            with self.assertRaises(PermissionError):
                await nats.connect_nats(
                    client_options={"token": "test-only"}
                )
            with self.assertRaises(PermissionError):
                await nats.connect_nats("nats://user:password@localhost:4222")

    def test_tool_rejects_unknown_operation(self):
        with self.assertRaisesRegex(ValueError, "op must be"):
            nats.nats_tool(op="delete_stream")


if __name__ == "__main__":
    unittest.main()
