# Local PostgreSQL, TimescaleDB and Redis adapters

These are optional Python clients, not vendored server implementations.
PostgreSQL and Redis connections are restricted to loopback; the current
machine must already have the relevant service running.

```powershell
python -m pip install ".[postgres]"
python -m pip install ".[redis]"
```

`postgresql` exposes metadata and an explicitly approved, parameter-bound,
single read-only `SELECT`/`SHOW`/`EXPLAIN` query. The transaction is put in
read-only mode, has a caller-bounded statement timeout (up to 10 seconds),
caps returned rows at 500 by default (1,000 maximum), query text at 16 KiB,
and JSON parameters at 64 KiB.
File-reading/writing, large-object, dblink/HTTP, backend-control, advisory-lock,
notification, sequence-write and sleep functions are blocked as defense in
depth. The PostgreSQL read-only transaction remains the primary write barrier;
this is not a general SQL parser and should not be exposed to untrusted SQL or
arbitrary user-defined functions. A local `.pgpass` or other libpq credential
source may still be used; `PGPASSWORD` is explicitly rejected pending an
OS-vault provider.

ClickHouse requests set server-side `readonly=1` and a five-second execution
limit. The adapter blocks common external/network/file table functions and
output-file clauses before sending a query. This does not replace server-side
network egress controls; keep the ClickHouse service itself isolated.

`timescaledb` shares the PostgreSQL client to inspect extension metadata and
list up to 100 hypertables through TimescaleDB's information views; both
operations are explicitly approved, read-only, and loopback-only. TimescaleDB's
upstream tree contains both Apache-2.0 and Timescale-licensed areas; no server
source is copied.

`redis` exposes ping and approval-gated namespaced JSON get/set/delete. All
keys are prefixed `oktimas:<namespace>:`, set TTL is required/capped, payload
size and reads of pre-existing values are capped at 1 MiB, non-finite numbers
are rejected, and remote hosts/password environment variables are rejected.
Redis server licensing varies by release: Redis 7.2 and earlier are
BSD-3-Clause; Redis 8+ has RSALv2/SSPLv1/AGPLv3 choices. This adapter copies no
server source and does not bundle Redis.
