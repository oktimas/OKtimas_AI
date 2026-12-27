# NATS integration

OKTIMAS connects to an existing NATS server using the optional official
`nats-py` asyncio client. The server and client are Apache-2.0 licensed and
compatible with OKTIMAS; no server source is vendored.

- [NATS Server](https://github.com/nats-io/nats-server)
- [NATS Python client](https://github.com/nats-io/nats.py)

## Setup

Install the optional client:

```powershell
python -m pip install ".[nats]"
```

Set `OKTIMAS_NATS_SERVERS` or pass `servers` to an operation. The default is
`nats://127.0.0.1:4222`. TLS URLs are supported. NATS username/password,
token, credentials-file, NKey/JWT, and direct TLS-context arguments are
rejected until an approved OS-vault credential provider is wired in; do not
pass secrets through tool arguments.

## Registered tool

`nats` supports:

- `info`: client/license metadata; no connection attempt.
- `publish`: JSON Core NATS message; requires `approved=true`.
- `request`: JSON request/reply; requires `approved=true`.
- `subscribe`: bounded ephemeral read, with a timeout and automatic
  unsubscribe.
- `jetstream_publish`: persistent JSON publish; requires approval.
- `jetstream_fetch`: bounded durable-consumer fetch; requires approval because
  it may create consumer state. Messages are not acknowledged unless
  `acknowledge=true` is explicitly supplied.

All message operations cap batch sizes and timeouts. Payloads are parsed only
as JSON or text; binary responses are returned as base64 data, never executed.
This layer connects anew for each registry invocation. The async functions in
`brain/nats_integration.py` are available to callers already running an event
loop, without the synchronous registry wrapper.

## Verification

Run:

```powershell
python -m unittest tests.test_nats_integration
```

Tests mock the NATS client boundary. They verify approval checks, Core
publish/request/subscription behavior, JetStream fetch acknowledgement, and
credential guards. A live NATS server and JetStream configuration are not
present in the test environment.
