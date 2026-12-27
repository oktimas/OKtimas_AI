# Apache Airflow adapter

The registered `airflow` tool calls a credential-free Airflow REST API on
loopback only (default `http://127.0.0.1:8080`). It can check health, list or
read DAGs, list DAG runs, and list/read task instances. List operations accept
a page size from 1 to 100 and read only the first page. IDs are URL-encoded.

Triggering a DAG is a state-changing operation and requires `approved=true`.
No authentication credentials are configured or sent; deploy an Airflow
instance with an appropriate local authentication policy before enabling use.
The adapter does not install Airflow or start a scheduler.
