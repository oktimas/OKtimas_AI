# External Repository Integration Queue: #72-150

Updated: 2026-11-29

Integrate one repository at a time in the listed order: confirm purpose and
license, inspect existing OKTIMAS coverage, extend rather than duplicate,
register discoverable capabilities, make dependencies optional where practical,
add focused tests and documentation, then record verified limitations. Existing
modules are audit candidates, not automatically counted as complete.

| # | Repository | Status | Notes |
|---:|---|---|---|
| 72 | [Temporal](https://github.com/temporalio/temporal) | Done | MIT; service integration via the official SDK, memory helpers and metadata; live server not configured. |
| 73 | [Temporal Python SDK](https://github.com/temporalio/sdk-python) | Done | MIT; async client/workflow APIs, optional dependency, discoverable `temporal_sdk` tool and explicit execution approval. |
| 74 | [Apache Kafka](https://github.com/apache/kafka) | Done | Apache-2.0 server/client; registered bounded read, topic listing, JSON publish with approval; optional client extra; 10/10 tests; live broker not configured. |
| 75 | [Redpanda](https://github.com/redpanda-data/redpanda) | API-only | Repository archived; custom Community Edition License, GitHub SPDX metadata null. Reuses Kafka protocol adapter only; no Redpanda source copied. 2/2 adapter tests pass. Redpanda-specific administration remains blocked on license review. |
| 76 | [NATS](https://github.com/nats-io/nats-server) | Done | Apache-2.0; optional `nats-py`; registered Core publish/request/bounded subscribe and JetStream publish/fetch with approval gates; 12/12 tests; live server not configured. |
| 77 | [RabbitMQ](https://github.com/rabbitmq/rabbitmq-server) | Done | MPL-2.0 server and BSD-3-Clause Pika client; registered publisher-confirmed persistent JSON publishing and bounded non-acking reads; explicit approvals for publishing/acknowledging; local-only guest connection pending OS-vault auth; optional `rabbitmq` extra; 10/10 focused tests; no live broker configured. |
| 78 | [n8n](https://github.com/n8n-io/n8n) | Blocked | Sustainable Use License 1.0; redistribution/commercial compatibility not established. No upstream source copied. Corrected the false MIT claim and mock workflow-success behavior; n8n API operations remain withheld. |
| 79 | [Airflow](https://github.com/apache/airflow) | Partial | Apache-2.0; loopback health/DAG/DAG-run/task-instance reads with 100-row page cap; DAG trigger is approval-gated; no auth credentials; focused tests/docs; scheduler not bundled. |
| 80 | [Celery](https://github.com/celery/celery) | Partial | BSD-3-Clause; optional client; local default broker worker inspection and approval-gated JSON-only task dispatch (64 KiB cap); broker connection bounds; no remote broker credentials or worker sandbox. |
| 81 | [Debezium](https://github.com/debezium/debezium) | Partial | Apache-2.0; loopback Connect list/status plus approval-gated connector create/delete; no auth credentials; focused tests exist. |
| 82 | [Hatchet](https://github.com/hatchet-dev/hatchet) | Queued | Upstream MIT confirmed. Existing extra is pinned to SDK v1, while current upstream docs/metadata describe v2 prerelease; no version-compatible client/server operation verified. Avoided guessing API or sending credentials. |
| 83 | [PostgreSQL](https://github.com/postgres/postgres) | Partial | PostgreSQL License; optional psycopg client; approval-gated loopback read-only queries with bound statement time, 16 KiB SQL/64 KiB JSON parameters, and capped rows; server is not bundled. |
| 84 | [Redis](https://github.com/redis/redis) | Partial | No Redis server source copied; optional redis-py client; loopback-only namespaced JSON get/set/delete with TTL, approval gates, finite-number validation, and 1 MiB read/write caps. Redis 8+ licensing differs by release; see database adapter notes. |
| 85 | [TimescaleDB](https://github.com/timescale/timescaledb) | Partial | Loopback PostgreSQL adapter provides approved read-only extension metadata and a capped hypertable listing; no TimescaleDB source or server is bundled; upstream licensing varies by area. |
| 86 | [ClickHouse](https://github.com/ClickHouse/ClickHouse) | Partial | Apache-2.0; loopback-only, approval-gated read-only SQL with readonly mode, time limit and external-file/network table-function denials; server not bundled. |
| 87 | [dbt](https://github.com/dbt-labs/dbt-core) | Queued | Apache-2.0; optional extra exists. Project macros can execute arbitrary code and access databases, so a sandbox and explicit target policy are required before running projects. |
| 88 | [Twilio Python](https://github.com/twilio/twilio-python) | Queued | MIT; optional SDK extra exists. No provider adapter or OS-vault credential path; outbound SMS/voice requires per-send approval. |
| 89 | [LiveKit Agents](https://github.com/livekit/agents) | Metadata-only | Apache-2.0 SDK metadata and OKTIMAS memory helpers; no live voice session/server integration verified. |
| 90 | [Pipecat](https://github.com/pipecat-ai/pipecat) | Metadata-only | BSD-2-Clause SDK metadata and OKTIMAS memory helpers; no live voice pipeline integration verified. |
| 91 | [Chatwoot](https://github.com/chatwoot/chatwoot) | Queued | MIT core; Enterprise areas have separate terms. API can expose customer conversations and mutate records; secure auth and explicit operation approvals are not configured. |
| 92 | [Novu](https://github.com/novuhq/novu) | Queued | License file was not found at the checked upstream paths; verify repository's current license before adoption. Notification delivery also needs provider credentials and per-send approval. |
| 93 | [Apprise](https://github.com/caronc/apprise) | Queued | BSD-2-Clause; broad notification URLs may contain credentials and trigger external sends; secret-safe configuration and explicit approval are required. |
| 94 | [Whisper](https://github.com/openai/whisper) | Partial | MIT; optional local inference; requires cached model weights and does not download them implicitly. Hardware/inference not verified. |
| 95 | [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | Partial | MIT; optional local inference; requires cached model weights and does not download them implicitly. Hardware/inference not verified. |
| 96 | [Cal.com](https://github.com/calcom/cal.com) | Queued | MIT; calendar access contains personal data and may create/cancel appointments; no auth or approval integration exists. |
| 97 | [Rasa](https://github.com/RasaHQ/rasa) | Partial | Apache-2.0; loopback health plus bounded `/model/parse` NLU operation; no credentials; server/model must be provisioned locally. |
| 98 | [scikit-learn](https://github.com/scikit-learn/scikit-learn) | Partial | BSD-3-Clause; retained pure-Python subset is clearly distinguished from optional official-package fit/predict for five allowlisted estimators; bounded/no persistence; scikit-learn 1.9.1 on Python 3.15 passed a real local linear-regression smoke test. |
| 99 | [XGBoost](https://github.com/dmlc/xgboost) | Partial | Apache-2.0; retained pure-Python approximation is distinguished from new optional official one-shot classifier/regressor fit-predict (25 trees, one thread, capped inputs, no persistence); official package is absent, runtime unverified. |
| 100 | [LightGBM](https://github.com/microsoft/LightGBM) | Partial | MIT; retained pure-Python approximation is distinguished from new optional official one-shot classifier/regressor fit-predict (25 trees, one thread, capped inputs, no persistence); official package is absent, runtime unverified. |
| 101 | [Prophet](https://github.com/facebook/prophet) | Partial | MIT; optional official Python client and registered local forecasting tool; input/horizon bounded; optional dependency/platform compatibility not verified. |
| 102 | [StatsForecast](https://github.com/Nixtla/statsforecast) | Partial | Apache-2.0; optional official Python client with registered bounded local forecast for AutoARIMA, AutoETS, AutoTheta, Naive and SeasonalNaive; fake-component tests added; dependency/runtime not verified. |
| 103 | [Darts](https://github.com/unit8co/darts) | Metadata-only | Optional SDK detection and OKTIMAS memory helpers; no registered forecast operation. |
| 104 | [CatBoost](https://github.com/catboost/catboost) | Partial | Apache-2.0; optional official local client with bounded fit/predict, no persistence/network, honest in-sample labeling; mock tests added; dependency/runtime not verified. |
| 105 | [MLflow](https://github.com/mlflow/mlflow) | Partial | Apache-2.0; local experiment-tracking approximation is registered; it is not the MLflow SDK/server or wire-compatible. |
| 106 | [Feast](https://github.com/feast-dev/feast) | Queued | Apache-2.0; optional SDK extra exists, but feature-store credentials/data sources are not configured and sensitive data access needs a secrets-provider boundary. |
| 107 | [SHAP](https://github.com/shap/shap) | Partial | MIT; registered Shapley-value simulation and plot data, not official explainers or model-integrated SHAP computation. |
| 108 | [promptfoo](https://github.com/promptfoo/promptfoo) | Partial | MIT; local rule-based prompt assertion harness; no real provider/model adapter by default, so results are not promptfoo upstream equivalence. |
| 109 | [DeepEval](https://github.com/confident-ai/deepeval) | Partial | Apache-2.0; local test/metric framework simulation; no calibrated LLM judge or official DeepEval runtime verified. |
| 110 | [Ragas](https://github.com/explodinggradients/ragas) | Metadata-only | SDK metadata/memory helpers; registered scoring capabilities are not verified as official Ragas metric execution. |
| 111 | [OpenAI Evals](https://github.com/openai/evals) | Partial | MIT upstream adapter and optional extra; datasets have separate licenses and provider-backed evaluation was not run. |
| 112 | [Inspect AI](https://github.com/UKGovernmentBEIS/inspect_ai) | Queued | MIT; optional extra exists. Evaluation tasks may execute untrusted code; isolated, resource-limited sandboxing must be verified before running tasks. |
| 113 | [Mesa](https://github.com/projectmesa/mesa) | Queued | Apache-2.0; no verified OKTIMAS simulation use case or runtime adapter identified yet. |
| 114 | [Locust](https://github.com/locustio/locust) | Queued | MIT; optional extra exists. Load generation can disrupt targets; requires an isolated test target, explicit rate limits, and approval before any run. |
| 115 | [pytest](https://github.com/pytest-dev/pytest) | Metadata-only | MIT; optional dependency detection and OKTIMAS memory helpers only; no dedicated pytest runner capability in the registry. |
| 116 | [Giskard](https://github.com/Giskard-AI/giskard) | Queued | Apache-2.0; model scanning/runtime behavior and project fit are not verified. |
| 117 | [Langfuse](https://github.com/langfuse/langfuse) | Partial | MIT core local observability layer and memory helpers; no live Langfuse server/client trace export verified. |
| 118 | [Arize Phoenix](https://github.com/Arize-ai/phoenix) | Metadata-only | Apache-2.0 metadata/memory integration; no Phoenix server tracing or evaluation API verified. |
| 119 | [Opik](https://github.com/comet-ml/opik) | Metadata-only | Existing integration/test files; live server and SDK tracing/evaluation behavior not verified in this pass. |
| 120 | [OpenTelemetry Collector](https://github.com/open-telemetry/opentelemetry-collector) | API-only | Apache-2.0; loopback health endpoint probe only; telemetry export/collector configuration not integrated. |
| 121 | [Prometheus](https://github.com/prometheus/prometheus) | Partial | Apache-2.0; loopback health and approval-gated PromQL query; live server not configured. |
| 122 | [Grafana](https://github.com/grafana/grafana) | API-only | AGPL-3.0; loopback health endpoint only; dashboards/data-source APIs not integrated. |
| 123 | [Sentry](https://github.com/getsentry/sentry) | Partial | Existing SDK integration and focused tests; live transport/event submission not verified; no credentials configured. |
| 124 | [Helicone](https://github.com/Helicone/helicone) | Queued | Apache-2.0; no adapter. Prompt/trace telemetry may leave the device, so a user-selected endpoint and explicit redaction/consent boundary are required. |
| 125 | [Guardrails AI](https://github.com/guardrails-ai/guardrails) | Partial | Apache-2.0; optional official SDK bindings plus a separate local layer; full guard runtime and current dependencies not verified. |
| 126 | [NeMo Guardrails](https://github.com/NVIDIA/NeMo-Guardrails) | Partial | Apache-2.0; registered local input/output guardrail subset, not full Colang runtime; focused tests exist. |
| 127 | [LLM Guard](https://github.com/protectai/llm-guard) | Queued | MIT; optional extra exists. Offline scanner/model cache behavior is not verified; no runtime tool is registered. |
| 128 | [Open Policy Agent](https://github.com/open-policy-agent/opa) | Partial | Apache-2.0; loopback health and approval-gated policy evaluation; no policy bundle management. |
| 129 | [PurpleLlama](https://github.com/meta-llama/PurpleLlama) | Queued | Llama 3.2 Community License applies to the Llama materials; component-level terms and security-evaluation scope need review; no source/model copied. |
| 130 | [Presidio](https://github.com/microsoft/presidio) | Partial | MIT; registered local PII rule subset, not official Presidio recognizers/NLP analyzers; focused tests exist. |
| 131 | [Garak](https://github.com/NVIDIA/garak) | Partial | Apache-2.0 metadata/adapter and focused tests; probe execution against real models was not run. |
| 132 | [Keycloak](https://github.com/keycloak/keycloak) | API-only | Apache-2.0; loopback health check only; no identity/admin operations or credentials configured. |
| 133 | [HashiCorp Vault](https://github.com/hashicorp/vault) | API-only | Loopback health probe only; no secrets are read/written and no credentials are sent. Vault 1.15+ is BUSL-1.1; release-specific terms need confirmation. Do not confuse this with OKTIMAS's separate local safety vault. |
| 134 | [Casbin](https://github.com/casbin/casbin) | Partial | Apache-2.0; existing policy engine/layer and tests; official Casbin SDK/runtime equivalence not established. |
| 135 | [OpenFGA](https://github.com/openfga/openfga) | API-only | Apache-2.0; loopback health check only; authorization model/check API not integrated. |
| 136 | [Superset](https://github.com/apache/superset) | API-only | Apache-2.0; loopback health check only; dashboard/query APIs not integrated. |
| 137 | [Metabase](https://github.com/metabase/metabase) | API-only | AGPL-3.0; loopback health check only; dashboard/query APIs not integrated. |
| 138 | [Next.js](https://github.com/vercel/next.js) | Partial | Next.js 14.2 already appears in the separate `frontend/` package for action history; integration with the main OKTIMAS dashboard and a build verification are still outstanding. |
| 139 | [shadcn/ui](https://github.com/shadcn-ui/ui) | Queued | MIT; no components are adopted. Integrate only as part of an approved frontend design change, not by vendoring the repository wholesale. |
| 140 | [Streamlit](https://github.com/streamlit/streamlit) | API-only | Apache-2.0; loopback app health endpoint probe only; no app construction/runtime integration. |
| 141 | [Gradio](https://github.com/gradio-app/gradio) | API-only | Apache-2.0; loopback config endpoint probe only; no app invocation/runtime integration. |
| 142 | [Refine](https://github.com/refinedev/refine) | Queued | MIT; no dependency or runtime adapter. It is a frontend framework choice and should not be added without resolving the existing dashboard architecture. |
| 143 | [Ollama](https://github.com/ollama/ollama) | Partial | MIT; local-only runtime API operations are registered; no downloads; local server/model not configured. |
| 144 | [vLLM](https://github.com/vllm-project/vllm) | Partial | Apache-2.0; local-only OpenAI-compatible runtime API operations registered; no model downloads/server verification. |
| 145 | [llama.cpp](https://github.com/ggml-org/llama.cpp) | Partial | MIT; local-only llama-server API operations registered; no model downloads/server verification. |
| 146 | [SGLang](https://github.com/sgl-project/sglang) | Partial | Apache-2.0; loopback-only OpenAI-compatible health, model listing, bounded chat and completion; no downloads/credentials; mock tests added; server/model not verified. |
| 147 | [Twenty CRM](https://github.com/twentyhq/twenty) | Queued | Mostly AGPL-3.0 with separately licensed MIT packages and marked Enterprise files; CRM data and API mutations need secure credentials and approvals. |
| 148 | [EspoCRM](https://github.com/espocrm/espocrm) | Metadata-only | Existing integration module covers metadata and OKTIMAS memory only; no CRM API operations. |
| 149 | [Zammad](https://github.com/zammad/zammad) | Queued | AGPL-3.0; ticket/customer data and API mutations need secure credentials and operation approvals. |
| 150 | [Frappe Helpdesk](https://github.com/frappe/helpdesk) | Queued | AGPL-3.0; ticket/customer data and API mutations need secure credentials and operation approvals. |

## Current coverage

The queue remains in progress; these rows distinguish usable service
operations from metadata-only and health-only adapters. No repository is
counted as fully integrated solely because an integration module or optional
dependency exists. Current table counts: 5 Done, 35 Partial, 8 Metadata-only,
10 API-only, 1 Blocked, and 20 Queued. Thus 5/79 (6.3%) are marked fully done
in this segment; that is not a measure of total OKTIMAS mission progress.

Validation: 49 focused offline tests passed for local services, PostgreSQL/
TimescaleDB/Redis, Celery, Prophet, StatsForecast, and CatBoost; the registry
contract test passed; 49 scikit-learn-layer/official-adapter tests passed, and
a real official scikit-learn 1.9.1 local fit/predict smoke test passed. Optional
psycopg2 and StatsForecast packages are absent, so those official runtime paths
were checked with mocks/unavailable-dependency handling rather than live services.
#78 remains blocked pending license review. Earlier request lists and their
duplicate repositories still need a separate reconciliation.
