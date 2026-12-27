# Redpanda integration

The supplied Redpanda repository is archived and its README identifies the
Redpanda Community Edition License; GitHub does not report a standard SPDX
license for the repository. OKTIMAS therefore does not vendor, copy, or
distribute Redpanda source code.

Redpanda describes itself as Kafka API-compatible. OKTIMAS exposes a
Redpanda-configured profile through the existing `kafka-python` integration,
reusing its topic listing, bounded reads, and explicitly approved JSON
publishing. This avoids duplicate Kafka client logic and adds no Redpanda
package dependency.

Set `OKTIMAS_REDPANDA_BOOTSTRAP_SERVERS` or pass `bootstrap_servers` to the
registered `redpanda` tool. All shared Kafka safety rules apply: reads are
bounded and do not commit offsets; publishing requires explicit approval;
credential-bearing options are rejected until an approved OS-vault credential
provider is available.

This protocol-level adapter does not provide Redpanda-specific administration,
commercial features, or a live server check. Those require separate license
review and a configured Redpanda service.

## References and checks

- [Redpanda repository](https://github.com/redpanda-data/redpanda)
- [Redpanda README/license statement](https://raw.githubusercontent.com/redpanda-data/redpanda/dev/README.md)
- [Apache Kafka integration](./apache_kafka_integration.md)
- `python -m unittest tests.test_redpanda_integration`

Tests confirm metadata and reuse of the shared Kafka adapter; no broker is
configured in the test environment.
