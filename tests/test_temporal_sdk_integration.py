"""Tests for temporal_sdk integration."""

import unittest
from unittest.mock import AsyncMock, Mock, patch

from brain import temporal_sdk_integration as sdk


class TemporalSDKIntegrationTests(unittest.IsolatedAsyncioTestCase):
    """Integration tests for Temporal SDK."""

    def test_is_temporal_sdk_available(self):
        """Test is_temporal_sdk_available function."""
        self.assertIsInstance(sdk.is_temporal_sdk_available(), bool)

    def test_temporal_sdk_get_info(self):
        """Test temporal_sdk_get_info function."""
        result = sdk.temporal_sdk_get_info()
        self.assertEqual(result["name"], "Temporal Python SDK")
        self.assertEqual(result["license"], "MIT")
        self.assertIn("available", result)

    async def test_connect_uses_official_async_client_api(self):
        temporal_client = Mock()
        client_type = Mock()
        client_type.connect = AsyncMock(return_value=temporal_client)

        with patch.object(sdk, "_TemporalClient", client_type):
            result = await sdk.connect_temporal_client(
                "temporal.example:7233", namespace="testing"
            )

        self.assertIs(result, temporal_client)
        client_type.connect.assert_awaited_once_with(
            "temporal.example:7233", namespace="testing"
        )

    async def test_execute_workflow_uses_id_and_queue(self):
        client = Mock()
        client.execute_workflow = AsyncMock(return_value="workflow result")

        result = await sdk.execute_temporal_workflow(
            client,
            "my.workflow",
            "workflow-123",
            "default-queue",
            args=("input",),
        )

        self.assertEqual(result, "workflow result")
        client.execute_workflow.assert_awaited_once_with(
            "my.workflow",
            "input",
            id="workflow-123",
            task_queue="default-queue",
        )

    async def test_workflow_options_cannot_override_execution_identity(self):
        client = Mock()
        with self.assertRaisesRegex(ValueError, "must not override"):
            await sdk.execute_temporal_workflow(
                client,
                "my.workflow",
                "workflow-123",
                "default-queue",
                workflow_options={"id": "different-id"},
            )
        client.execute_workflow.assert_not_called()

    async def test_connect_reports_missing_optional_sdk(self):
        with patch.object(sdk, "_TemporalClient", None):
            with self.assertRaisesRegex(RuntimeError, r"pip install \.\[temporal\]"):
                await sdk.connect_temporal_client()

    def test_registry_dispatch_requires_workflow_approval(self):
        with self.assertRaises(PermissionError):
            sdk.temporal_sdk_tool(
                op="execute_workflow",
                workflow_name="my.workflow",
                workflow_id="workflow-123",
                task_queue="default-queue",
            )


if __name__ == "__main__":
    unittest.main()
