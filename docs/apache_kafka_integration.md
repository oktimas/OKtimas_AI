# Apache Kafka integration

OKTIMAS connects to an existing Apache Kafka cluster through the optional
`kafka-python` client. It does not vendor or install the Kafka broker.

## Licensing

The Apache Kafka server and `kafka-python` client are both Apache-2.0 licensed,
compatible with OKTIMAS. No upstream implementation code is copied.

- [Apache Kafka](https://github.com/apache/kafka)
- [kafka-python](https://github.com/dpkp/kafka-python)

## Setup

Install the optional Python client:

```powershell
python -m pip install ".[kafka]"
```

Set `OKTIMAS_KAFKA_BOOTSTRAP_SERVERS` to the broker list, or pass
`bootstrap_servers` to an operation. Defaults to `localhost:9092`. Non-secret
TLS and transport options can be passed via `client_options`. Credential-bearing
SASL and private-key password options are intentionally rejected until an
approved OS-vault credential provider is wired in; never pass secrets as tool
arguments. Broker reachability is checked only when an operation connects.

## Tool operations

The registered `apache_kafka` tool supports:

- `info`: client metadata; does not contact a broker.
- `list_topics`: fetch and sort topic names.
- `consume`: read at most `max_records` JSON messages; auto-commit is disabled
  and offsets are not committed.
- `produce`: publish one JSON message. Requires `approved=true` after
  reviewing the broker, topic, key, payload, and effects.

Example:

```python
from brain.tool_registry import TOOLS

receipt = TOOLS["apache_kafka"]["func"](
    op="produce",
    topic="agent-events",
    key="run-001",
    value={"event": "completed"},
    approved=True,
)
```

Broker addresses and non-secret options can be supplied at call time; the
integration doesn't display or persist them. Only use `approved=true` after
the normal OKTIMAS approval process has authorized that exact publish
operation.

## Verification

Run:

```powershell
python -m unittest tests.test_apache_kafka_integration
```

The tests mock the client boundary and verify publish approval, JSON encoding,
bounded non-committing reads, metadata handling, credential guards, and cleanup.
Live broker connectivity requires a configured Kafka cluster and was not tested
by the mocked suite.
