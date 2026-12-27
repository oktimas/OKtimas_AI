# Temporal integration

OKTIMAS integrates the Temporal server and official Python SDK as optional
workflow orchestration capabilities. The server is a separate service; this
integration does not install, start, or expose it automatically.

## Licensing and attribution

Both `temporalio/temporal` and `temporalio/sdk-python` are MIT-licensed. Their
licenses are compatible with OKTIMAS. This integration calls the published
Python SDK and does not vendor or copy upstream implementation code.

- [Temporal server](https://github.com/temporalio/temporal)
- [Temporal Python SDK](https://github.com/temporalio/sdk-python)
- [SDK client documentation](https://docs.temporal.io/develop/python/client/temporal-client)

## Setup

Install the optional Python SDK extra:

```powershell
python -m pip install ".[temporal]"
```

Run a Temporal service separately. For local development, the default address
is `localhost:7233` and the default namespace is `default`. Override them with
`TEMPORAL_ADDRESS` and `TEMPORAL_NAMESPACE`, or pass connection options to the
Python API. Cloud TLS and authentication options should be passed through the
SDK's supported connection options; keep credentials in the OS vault or
environment, never in source control.

## Usage

The `temporal_sdk` tool provides `info` and `execute_workflow` operations.
Workflow execution requires `approved=true`, a workflow type/name, a unique
workflow ID, and a task queue. It connects to the configured Temporal service
and waits for the execution result. The SDK cannot confirm service reachability
until an actual connection is attempted.

For applications already running an asyncio event loop, use the async API:

```python
from brain.temporal_sdk_integration import (
    connect_temporal_client,
    execute_temporal_workflow,
)

client = await connect_temporal_client()
result = await execute_temporal_workflow(
    client,
    workflow_name="example.workflow",
    workflow_id="example-001",
    task_queue="example-task-queue",
    args=("input",),
)
```

The tool's approval flag is an integration-level guard, not a substitute for
OKTIMAS's user approval flow. Do not set it until the workflow, destination,
arguments, and possible external effects have been reviewed.

## Verification and limitations

Run the focused checks with:

```powershell
python -m unittest tests.test_temporal_integration tests.test_temporal_sdk_integration
```

Tests mock the SDK boundary, so they verify client configuration, workflow
dispatch, and the approval guard without contacting a Temporal service. A live
end-to-end run additionally requires a running server, a registered workflow
worker, and an authorized task queue.
