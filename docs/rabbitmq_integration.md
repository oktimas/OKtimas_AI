# RabbitMQ integration

OKTIMAS connects to an existing RabbitMQ broker through the optional Pika
client. The RabbitMQ server is MPL-2.0 licensed and Pika is BSD-3-Clause;
neither upstream repository's source is copied into OKTIMAS.

- [RabbitMQ Server](https://github.com/rabbitmq/rabbitmq-server)
- [Pika Python client](https://github.com/pika/pika)

## Setup and connection boundary

Install the optional client:

```powershell
python -m pip install ".[rabbitmq]"
```

By default, the adapter connects to `localhost:5672`, virtual host `/`, using
RabbitMQ's local-only `guest` account. `OKTIMAS_RABBITMQ_HOST` and
`OKTIMAS_RABBITMQ_PORT` can configure the local broker address. Remote hosts
are deliberately blocked until OKTIMAS has an approved OS-vault credential
provider; credentials cannot be passed through tool arguments. A live RabbitMQ
server must be installed and started separately.

## Registered tool

The `rabbitmq` tool supports:

- `info`: adapter, client and license metadata; no broker connection.
- `check_connection`: verifies local broker access without changing broker
  state.
- `publish`: JSON message to an existing exchange, with persistent delivery,
  mandatory routing and publisher confirms. Requires `approved=true`.
- `consume`: fetches up to 100 messages from an existing queue. Reads do not
  acknowledge messages, so closing the channel returns them to the queue.
  Setting `acknowledge=true` removes messages and requires `approved=true`.

No exchange or queue is declared automatically. Timeouts are capped at 60
seconds; publish payloads must be JSON serializable. Broker and serialization
errors are surfaced to the caller rather than reported as success.

## Verification

Run:

```powershell
python -m unittest tests.test_rabbitmq_integration
```

The focused tests mock the Pika boundary and verify approval checks,
publisher-confirm behavior, persistent JSON publishing, bounded non-acking
reads and remote-credential restrictions. They do not prove live broker
interoperability; no broker is configured in the test environment.
