# OKTIMAS — Repositories 221-240 native integration

**Status:** clean-room native adapters + renderers + checks + registry + tests + this doc.  
**No upstream source vendored.** `upstream_code_vendored=false`.  
**No full upstream verification.** `full_upstream_verified=false`.  
**Licenses:** `pending-verification` in OKTIMAS profiles unless separately verified with evidence; never assumed compatible.  
**No copying** incompatible or any upstream code into MIT core.  
**Approvals:** user supplied repository list + all approvals; no hidden external sending; no Tier-3.  
**No git commit/push/reset/clean.**

## Source of truth

- Native module: `brain/repos_221_240.py`
- Registry: `brain/tool_registry.py`
- Tests: `tests/test_repos_221_240.py`
- Separate existing `brain.empire_*` / `openmetadata_integration` / `trino_integration` / `clickhouse_integration` / `redpanda_integration` adapters are not claimed as merged into this namespace.

### Numbering conflict (explicitly separated)

Existing `docs/EMPIRE_BATCH_221_860_INTEGRATION.md` has its own `#221-#860` list; in that list `#221` is **Starship**, not OpenMetadata. This document implements **a separate requested repositories 221-240 list** numbered independently. Nothing was renumbered, merged, or reset. Specifically, OpenMetadata already appears in an older generated `empire_*` adapter with `list_id=760`, but this integration does not assume it is registered or verified; no duplicate registry key conflict is introduced by using `repos_221_240_*`.

Prometheus: user note says **“Prometheus done? (already) - Thanos”**. This document does not renumber Prometheus; it integrates **Thanos** at **234**. Cortex **235**, Mimir **236**.

## Repository checklist 221-240

| # | Repo | Upstream | Native clean-room mapping |
|---|---|---|---|
| 221 | OpenMetadata | https://github.com/open-metadata/OpenMetadata | `render_metadata_entity`, `render_lineage`, `render_metadata_search`, FQN + column lineage + tags + owners + description scaffolds |
| 222 | Trino | https://github.com/trinodb/trino | safe read-only SQL, `LIMIT`, identifier quoting, `EXPLAIN`, `table_scan`, connector-check status |
| 223 | Presto | https://github.com/prestodb/presto | safe read-only SQL, `LIMIT`, identifier quoting, `EXPLAIN`, session/catalog checks scaffolds |
| 224 | Apache Drill | https://github.com/apache/drill | safe query rendering, `LIMIT`, schema/file checks scaffolds |
| 225 | Dremio | https://github.com/dremio/dremio-oss | safe query rendering, `LIMIT`, source/reflection checks scaffolds; user `check karo`, canonical `dremio-oss` |
| 226 | StarRocks | https://github.com/StarRocks/starrocks | safe query rendering, `LIMIT`, `render_starrocks_materialized_view`, materialized-view scaffolds |
| 227 | Apache Doris | https://github.com/apache/doris | safe query rendering, `LIMIT`, OLAP table scaffolds |
| 228 | ClickHouse | https://github.com/ClickHouse/ClickHouse | safe query rendering, `LIMIT`, `render_clickhouse_mergetree`, `render_clickhouse_projection`, `render_clickhouse_materialized_view` |
| 229 | Pinot | https://github.com/apache/pinot | safe query rendering, `LIMIT`, `render_pinot_schema`, table config scaffold |
| 230 | Druid | https://github.com/apache/druid | safe query rendering, `LIMIT`, `render_druid_ingestion` |
| 231 | QuestDB | https://github.com/questdb/questdb | safe query rendering, `LIMIT`, time-series scaffolds |
| 232 | TimescaleDB | https://github.com/timescale/timescaledb | safe query rendering, `LIMIT`, `render_timescale_hypertable`, `render_timescale_continuous_aggregate` |
| 233 | InfluxDB | https://github.com/influxdata/influxdb | `render_influx_line`, escaping + type checks, `render_influxql`, Flux scaffold, no raw unsafe `WHERE` |
| 234 | Thanos | https://github.com/thanos-io/thanos | `render_promql_query`, `render_promql_range`, sidecar/query checks, long-term storage mapping |
| 235 | Cortex | https://github.com/cortexproject/cortex | PromQL instant/range, `render_remote_write`, tenant header **name** only, no secret values |
| 236 | Mimir | https://github.com/grafana/mimir | PromQL instant/range, `render_remote_write`, scaling checks, no secret values |
| 237 | Loki | https://github.com/grafana/loki | `render_logql`, label validation + escaping, pipeline, `query_range` envelope |
| 238 | Tempo | https://github.com/grafana/tempo | `render_traceql`, `render_trace_id`, span query scaffold, service/duration/status filters |
| 239 | Grafana | https://github.com/grafana/grafana | `render_grafana_dashboard`, `render_grafana_panel`, safe panel types, query panels, datasource checks |
| 240 | Redpanda | https://github.com/redpanda-data/redpanda | `render_topic`, `render_produce`, `render_consume`; **previews only, nothing sent**; partitions/retention checks; Kafka-compatible |

## Tool registry

Master tools:
- `repos_221_240`
- `repos_221_240_status` (`op=list|status|check|license|doctor`, `key` optional)

Per repo tools (all registered, no `setdefault` conflicts with `repos_221_240_*` namespace):
- `repos_221_240_openmetadata`
- `repos_221_240_trino`
- `repos_221_240_presto`
- `repos_221_240_apache_drill`
- `repos_221_240_dremio_oss`
- `repos_221_240_starrocks`
- `repos_221_240_apache_doris`
- `repos_221_240_clickhouse`
- `repos_221_240_pinot`
- `repos_221_240_druid`
- `repos_221_240_questdb`
- `repos_221_240_timescaledb`
- `repos_221_240_influxdb`
- `repos_221_240_thanos`
- `repos_221_240_cortex`
- `repos_221_240_mimir`
- `repos_221_240_loki`
- `repos_221_240_tempo`
- `repos_221_240_grafana`
- `repos_221_240_redpanda`

Per-repo `text` accepts:
```text
check
status
info
license
doctor
help
native <native_op> [json]
<native_op> [json]
```
JSON form:
```json
{"op": "native", "native_op": "query", "query": "SELECT 1", "limit": 10}
```

## Native ops

### SQL OLAP
`query` / `render_query` / `sql`, `explain`, `table_scan`, `limit`, safe read-only validation. Mutating SQL, DDL, admin commands, multiple statements, unsafe `WHERE`, unsafe identifiers are rejected. Query renderers **do not execute**.

Additional:
- ClickHouse `mergetree`, `projection`, `materialized_view`
- StarRocks `materialized_view`
- Pinot `schema`
- Druid `ingestion`
- TimescaleDB `hypertable`, `continuous_aggregate`
- Doris table scaffolds. No materialized-view rendering is claimed for Doris unless listed above; no scaffold is claimed tested against upstream syntax.

### OpenMetadata
`entity`, `lineage`, `search`, `render_metadata_entity`, `render_lineage`, `render_metadata_search`.

### InfluxDB
`line`, `line_protocol`, `render_influx_line`; `query`, `influxql`; `flux`. Line protocol escaping tested; no raw unsafe `WHERE`.

### Thanos / Cortex / Mimir
`query`, `promql`, `metric`, `range`, `query_range`, `remote_write`. Construction only; no network send. No secrets. Tenant value is placeholder `<tenant>`; only header **name** is rendered.

### Loki
`query`, `logql`, `logs`, `selector`, `pipeline`. Label key validation + value escaping. Pipeline stages are rendered; not executed.

### Tempo
`query`, `traceql`, `traces`, `trace_id`, `span`. Trace ID validation; service/name/duration/status rendering.

### Grafana
`dashboard`, `panel`, `query`, `render_dashboard`, `render_panel`. Safe panel types. No plugin install; no external Grafana API call.

### Redpanda
`topic`, `produce`, `consume`, `render_produce`. Preview envelopes only. `sent=false`, `executes=false`, `received=false`. Nothing leaves device. No secrets in headers unless caller supplies; caller must not log secrets. This adapter does not send them.

## What is NOT claimed
- No actual OpenMetadata, Trino, Presto, Drill, Dremio, StarRocks, Doris, ClickHouse, Pinot, Druid, QuestDB, TimescaleDB, InfluxDB, Thanos, Cortex, Mimir, Loki, Tempo, Grafana, or Redpanda service started.
- No Docker/Java/C++/Rust cluster built; no packages installed; no external cluster query; no full upstream test suite; no feature parity; no upstream source vendoring.
- No license incompatible copying; license `pending-verification` until upstream `LICENSE`/`COPYING`/README evidence + legal check. No GitHub API rate-limit workaround; no secrets.
- No existing uncommitted work reverted; no `git reset/clean`, no `git commit`, no `git push`, no `--no-verify`.

## License-scan evidence (temporary shallow clones, no source copied)

Temporary scan `git clone --depth 1 --filter=blob:none --no-checkout` + `git show HEAD:<license-file>`. **Heuristic scanner + spot checks, not legal verification.** OKTIMAS profiles remain `pending-verification`; no upstream source copied regardless. JSON artifact in temp `oktimas_license_scan_221_240/license_scan_221_240.json`. `UNKNOWN` extras usually README/NOTICE references or dual/multiple notices, not proof of no license; `UNKNOWN` license itself means unverified.

| # | Scan result | Evidence |
|---|---|---|
| 221 | Apache-2.0 | `LICENSE` (+ `NOTICE`, README) |
| 222 | Apache-2.0 | `LICENSE`; extra README match unknown not negative |
| 223 | Apache-2.0 | `LICENSE` + README |
| 224 | Apache-2.0 | `LICENSE` + `NOTICE` + README |
| 225 | Apache-2.0 | `LICENSE` + `NOTICE` + README (`dremio-oss`) |
| 226 | Apache-2.0 | `LICENSE.txt`; extra README match unknown not negative |
| 227 | Apache-2.0 | `LICENSE.txt` + README |
| 228 | Apache-2.0 | `LICENSE`; extra README match unknown not negative |
| 229 | Apache-2.0 | `LICENSE` + `NOTICE` + README (additional match) |
| 230 | Apache-2.0 | `LICENSE` + `NOTICE` + README (additional match) |
| 231 | Apache-2.0 | `LICENSE.txt`; extra README match unknown not negative |
| 232 | Apache-2.0 + other notices / possible mixed | `LICENSE`, `LICENSE-APACHE`, `NOTICE`, README; need legal review for exact Timescale licensing |
| 233 | Apache-2.0 | `LICENSE-APACHE`; extra README match unknown not negative; check `LICENSE-MIT` if upstream vendoring is considered |
| 234 | Apache-2.0 | `LICENSE`; extra README match unknown not negative |
| 235 | Apache-2.0 | `LICENSE`; extra README match unknown not negative |
| 236 | AGPL-3.0 | `LICENSE` + README |
| 237 | AGPL-3.0 | `LICENSE` + README |
| 238 | AGPL-3.0 | `LICENSE` + README |
| 239 | AGPL-3.0 | `LICENSE` + README |
| 240 | Redpanda Community License + BSL 1.1 (not permissive; review) | README `licenses/rcl.md`; `licenses/rcl.md`; `licenses/bsl.md` `Redpanda Business Source License 1.1` |

**AGPL/GPL-style, BSL, RCL, mixed, UNKNOWN, or otherwise incompatible repos remain excluded from MIT vendoring.** Native clean-room renderers do not copy upstream code and do not create derivative upstream source. No legal conclusion beyond scan evidence.

## Dependency merge
No runtime dependencies added; standard library only. `pyproject.toml`, `requirements.lock.txt`, `requirements*.txt` not changed. Upstream services remain optional external deployments, not silently installed.

## Verification commands
```bash
python -m unittest tests.test_repos_221_240
python scripts/run_tests.py tests.test_repos_221_240 tests.test_empire_kernel
python scripts/precommit_check.py --all
python -m scripts.verify --allow-onedrive
```
Results for this change are recorded in `_repos_221_240_*.log` + verification logs; verify only what actually ran.

## Safety
Every action needs authority. No destructive/move/overwrite outside this new `repos_221_240` namespace + tests + docs. No secrets read/written/printed. No production query execution. No external send. No `send_email`, no publish, no payment, no Tier-3. Renderers reject mutation/DDL for safety. User-provided placeholders `<tenant>` / `<bucket>` must not be replaced with real secrets in logs.

## Summary format
- **Plan:** Repos 221-240 clean-room native + tests + docs + registry + license scan.
- **Approval:** all approvals supplied; safe Tier-0/1 only.
- **Result:** verified outputs printed separately; no `10/10` claim.
- **Changed:** `brain/repos_221_240.py`, `tests/test_repos_221_240.py`, `docs/REPOS_221_240_INTEGRATION.md`, `brain/tool_registry.py`.
- **Can undo:** remove/revert only these new edits; no upstream repo cloned into OKTIMAS; no package installed; no commit.
- **Logged:** local test logs; no secrets. No external actions.
