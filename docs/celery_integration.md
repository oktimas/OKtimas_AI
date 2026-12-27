# Celery adapter

The registered `celery_tasks` tool can inspect workers and dispatch a Celery
task to the local default AMQP broker (`127.0.0.1:5672`, guest credentials).
The adapter does not accept a broker URL, credentials, or remote hosts. Broker
connect attempts are bounded; inspect uses a caller timeout capped at 10
seconds.

Task dispatch is arbitrary worker-side execution and requires
`approved=true`. Arguments must be JSON values, at most 100 positional items
and 100 keyword entries, with a combined serialized size of at most 65,536
bytes. These controls do not make an untrusted broker or worker safe; use only
with a broker and workers the user controls. Celery is optional and is not
installed or started by this adapter.
