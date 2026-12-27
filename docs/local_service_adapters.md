# Local service API adapters

These OKTIMAS tools call explicitly allowlisted HTTP endpoints on loopback
only. They do not vendor service source or accept credentials. Redirects and
non-loopback hosts are rejected, responses are capped at 1 MiB, and timeouts
at 15 seconds.

Supported tools: `airflow` (health, DAG list/detail, approval-gated DAG
trigger), `debezium` (connector list/status, approval-gated create/delete),
`clickhouse` (approval-gated single read-only query), `rasa`, `superset`,
`metabase`, `otel_collector`, `streamlit`, `gradio`, and `sglang` (health or
local app configuration endpoint).

Default ports are the services' common local ports; set the corresponding
`OKTIMAS_<SERVICE>_URL` variable to a credential-free `http://localhost`,
`http://127.0.0.1`, or `http://[::1]` address to change them. Tool arguments
can also provide a loopback `base_url`. Authenticated or remote deployments
are not supported until a secure credential provider is integrated.

The ClickHouse tool requires explicit approval for every query, rejects
mutating SQL, multiple statements, remote table functions and SQL comments.
Arbitrary remote URLs, credentials and redirects are not accepted. The API
adapters use upstream HTTP interfaces; they do not execute or install upstream
server code.
