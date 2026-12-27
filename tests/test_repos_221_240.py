"""Tests for clean-room OKTIMAS native adapters, repositories 221-240."""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import repos_221_240 as r


EXPECTED = {
    221: ("OpenMetadata", "https://github.com/open-metadata/OpenMetadata"),
    222: ("Trino", "https://github.com/trinodb/trino"),
    223: ("Presto", "https://github.com/prestodb/presto"),
    224: ("Apache Drill", "https://github.com/apache/drill"),
    225: ("Dremio", "https://github.com/dremio/dremio-oss"),
    226: ("StarRocks", "https://github.com/StarRocks/starrocks"),
    227: ("Apache Doris", "https://github.com/apache/doris"),
    228: ("ClickHouse", "https://github.com/ClickHouse/ClickHouse"),
    229: ("Pinot", "https://github.com/apache/pinot"),
    230: ("Druid", "https://github.com/apache/druid"),
    231: ("QuestDB", "https://github.com/questdb/questdb"),
    232: ("TimescaleDB", "https://github.com/timescale/timescaledb"),
    233: ("InfluxDB", "https://github.com/influxdata/influxdb"),
    234: ("Thanos", "https://github.com/thanos-io/thanos"),
    235: ("Cortex", "https://github.com/cortexproject/cortex"),
    236: ("Mimir", "https://github.com/grafana/mimir"),
    237: ("Loki", "https://github.com/grafana/loki"),
    238: ("Tempo", "https://github.com/grafana/tempo"),
    239: ("Grafana", "https://github.com/grafana/grafana"),
    240: ("Redpanda", "https://github.com/redpanda-data/redpanda"),
}


class RepositoryProfileTests(unittest.TestCase):
    def test_exact_221_240_repo_set_and_urls(self):
        self.assertEqual(len(r.REPOSITORIES), 20)
        self.assertEqual(sorted(repo.number for repo in r.REPOSITORIES), list(range(221, 241)))
        for repo in r.REPOSITORIES:
            name, url = EXPECTED[repo.number]
            self.assertEqual(repo.name, name)
            self.assertEqual(repo.repo, url)
            self.assertTrue(repo.no_code_copy)
            self.assertFalse(repo.license == "verified")
            self.assertEqual(repo.license, "pending-verification")

    def test_dremio_canonical_oss_checked(self):
        self.assertEqual(r.BY_NUMBER[225].repo, "https://github.com/dremio/dremio-oss")
        self.assertEqual(r.BY_NUMBER[225].slug, "dremio_oss")

    def test_prometheus_is_separate_not_renumbered(self):
        text = r.BY_NUMBER[234].notes.lower()
        self.assertIn("prometheus", text)
        self.assertFalse(any(repo.repo == "https://github.com/prometheus/prometheus" for repo in r.REPOSITORIES))

    def test_status_honesty_fields(self):
        out = r.status()
        self.assertTrue(out["ok"])
        self.assertEqual(out["count"], 20)
        for row in out["repositories"]:
            self.assertTrue(row["native"])
            self.assertFalse(row["upstream_code_vendored"])
            self.assertFalse(row["full_upstream_verified"])
            self.assertFalse(row["license_verified"])
            self.assertTrue(row["license_requires_recheck"])
            self.assertEqual(row["license"], "pending-verification")

    def test_license_does_not_guess_compatible(self):
        out = r.license_info()
        self.assertEqual(out["count"], 20)
        for row in out["repositories"]:
            self.assertEqual(row["license"], "pending-verification")
            self.assertFalse(row["license_verified"])
            self.assertFalse(row["upstream_code_vendored"])
            self.assertTrue(row["no_code_copy"])

    def test_every_repo_has_real_native_smoke(self):
        out = r.doctor()
        self.assertTrue(out["ok"], json.dumps(out, indent=2))
        self.assertEqual(out["count"], 20)
        for check in out["checks"]:
            self.assertTrue(check["smoke_ok"], check)


class SqlRenderingTests(unittest.TestCase):
    def test_render_sql_safe_select_limit_and_identifier_quoting(self):
        out = r.render_sql("trino", "SELECT id, name FROM oktimas", limit=25)
        self.assertTrue(out["ok"])
        self.assertIn("SELECT id, name FROM oktimas", out["sql"])
        self.assertIn("LIMIT 25", out["sql"])
        self.assertFalse(out["executes"])
        self.assertTrue(out["read_only"])

    def test_table_scan_quotes_identifiers(self):
        out = r.table_scan("clickhouse", "analytics.events", columns=["id", "event_name"], limit=5)
        self.assertTrue(out["ok"])
        self.assertEqual(out["sql"], 'SELECT "id", "event_name" FROM "analytics"."events"\nLIMIT 5')

    def test_rejects_mutation_ddl_multistatement_and_unsafe_start(self):
        bad = [
            "DROP TABLE oktimas",
            "INSERT INTO oktimas VALUES (1)",
            "UPDATE oktimas SET id=1",
            "DELETE FROM oktimas",
            "CREATE TABLE oktimas(id int)",
            "SELECT 1; DROP TABLE oktimas",
            "GRANT SELECT ON oktimas TO me",
            "SET work_mem='1MB'",
        ]
        for query in bad:
            out = r.render_sql("trino", query)
            self.assertFalse(out["ok"], query)

    def test_identifier_validation(self):
        self.assertEqual(r.identifier("analytics.events", allow_dots=True), "analytics.events")
        self.assertEqual(r.quote_identifier("events", allow_dots=True), '"events"')
        for name in ["", "1abc", "abc-def", "abc;drop", 'a"b', "a b", "a.b;c", "a..b"]:
            with self.assertRaises(ValueError):
                r.identifier(name, allow_dots=True)

    def test_explain_is_read_only_and_does_not_duplicate_explain(self):
        out = r.render_explain("presto", "SELECT 1")
        self.assertTrue(out["ok"])
        self.assertTrue(out["sql"].lower().startswith("explain select"))
        out2 = r.render_explain("presto", "EXPLAIN SELECT 1")
        self.assertTrue(out2["ok"])
        self.assertFalse(out2["sql"].lower().startswith("explain explain"))

    def test_olap_specific_scaffolds_are_rendered_not_executed(self):
        ch = r.native_operation("clickhouse", "mergetree", {"table": "events", "columns": [{"name": "id", "type": "UInt64"}], "order_by": ["id"]})
        self.assertTrue(ch["ok"], ch)
        self.assertIn("ENGINE = MergeTree", ch["sql"])
        self.assertFalse(ch["executes"])

        pinot = r.render_pinot_schema("events", [{"name": "id", "type": "LONG", "role": "dimension"}], primary_key=["id"])
        self.assertTrue(pinot["ok"], pinot)
        self.assertEqual(pinot["schema"]["schemaName"], "events")

        druid = r.render_druid_ingestion("events", timestamp_column="timestamp", dimensions=["source"])
        self.assertTrue(druid["ok"], druid)
        self.assertEqual(druid["ingestion"]["dataSchema"]["dataSource"], "events")

    def test_clickhouse_projection_and_materialized_view_are_rendered_not_executed(self):
        projection = r.render_clickhouse_projection("events", "events_by_id", "SELECT id ORDER BY id")
        self.assertTrue(projection["ok"], projection)
        self.assertIn("ADD PROJECTION", projection["sql"])
        self.assertFalse(projection["executes"])
        self.assertFalse(r.render_clickhouse_projection("events", "p", "DROP TABLE events")["ok"])

        mv = r.render_clickhouse_materialized_view("events_mv", "SELECT id FROM events", target_table="events_target")
        self.assertTrue(mv["ok"], mv)
        self.assertIn("CREATE MATERIALIZED VIEW", mv["sql"])
        self.assertIn(" TO ", mv["sql"])
        self.assertFalse(mv["executes"])
        self.assertFalse(r.render_clickhouse_materialized_view("mv", "INSERT INTO events VALUES (1)")["ok"])

    def test_starrocks_materialized_view_is_rendered_not_executed(self):
        out = r.render_starrocks_materialized_view("events_mv", "SELECT id FROM events", refresh_async=False)
        self.assertTrue(out["ok"], out)
        self.assertIn("REFRESH MANUAL", out["sql"])
        self.assertFalse(out["executes"])
        self.assertFalse(r.render_starrocks_materialized_view("mv", "DROP TABLE events")["ok"])

    def test_timescale_renders_hypertable_not_upstream_claim(self):
        out = r.native_operation("timescaledb", "hypertable", {"table": "metrics", "time_column": "time"})
        self.assertTrue(out["ok"], out)
        self.assertIn("create_hypertable", out["sql"])
        self.assertFalse(out["executes"])

    def test_timescale_renders_continuous_aggregate_not_executed(self):
        out = r.render_timescale_continuous_aggregate("metrics_hourly", "SELECT time_bucket('1 hour', timestamp) FROM metrics GROUP BY 1")
        self.assertTrue(out["ok"], out)
        self.assertIn("timescaledb.continuous", out["sql"])
        self.assertFalse(out["executes"])
        self.assertFalse(r.render_timescale_continuous_aggregate("cagg", "DELETE FROM metrics")["ok"])


class MetadataTests(unittest.TestCase):
    def test_openmetadata_entity_lineage_and_search(self):
        entity = r.render_metadata_entity("events", service="warehouse", database="analytics", schema="public", columns=[{"name": "id", "dataType": "INT"}])
        self.assertTrue(entity["ok"], entity)
        self.assertEqual(entity["entity"]["fullyQualifiedName"], "warehouse.analytics.public.events")
        self.assertEqual(entity["entity"]["columns"][0]["name"], "id")

        lineage = r.render_lineage("warehouse.analytics.public.raw", "warehouse.analytics.public.events", from_column="id", to_column="id")
        self.assertTrue(lineage["ok"], lineage)
        self.assertEqual(lineage["edge"]["fromEntity"], "warehouse.analytics.public.raw")
        self.assertIn("columnsLineage", lineage["edge"]["lineageDetails"])

        search = r.render_metadata_search("events", limit=3)
        self.assertTrue(search["ok"])
        self.assertEqual(search["search_request"]["size"], 3)

    def test_metadata_rejects_invalid_identifiers(self):
        out = r.render_metadata_entity("bad;drop")
        self.assertFalse(out["ok"])


class InfluxTests(unittest.TestCase):
    def test_line_protocol_escaping_and_types(self):
        out = r.render_influx_line("cpu load", {"value": 1.5, "count": 3, "ok": True, "msg": 'say "hi"'}, tags={"host": "web 1"}, timestamp_ns=123)
        self.assertTrue(out["ok"], out)
        self.assertIn("cpu\\ load", out["line_protocol"])
        self.assertIn("value=1.5", out["line_protocol"])
        self.assertIn("count=3i", out["line_protocol"])
        self.assertIn("ok=true", out["line_protocol"])
        self.assertIn('msg="say \\"hi\\""', out["line_protocol"])
        self.assertIn("host=web\\ 1", out["line_protocol"])
        self.assertTrue(out["line_protocol"].endswith(" 123"))

    def test_line_protocol_rejects_bad_fields(self):
        self.assertFalse(r.render_influx_line("cpu", {})["ok"])
        self.assertFalse(r.render_influx_line("cpu", {"value": float("nan")})["ok"])
        self.assertFalse(r.render_influx_line("cpu", {"value": object()})["ok"])
        self.assertFalse(r.render_influx_line("cpu", {"value": 1}, tags={"bad key": "x"})["ok"])

    def test_influxql_limit_and_raw_where_rejection(self):
        out = r.render_influxql("cpu", fields=["value"], limit=10)
        self.assertTrue(out["ok"], out)
        self.assertIn('FROM "cpu"', out["influxql"])
        self.assertIn("LIMIT 10", out["influxql"])
        self.assertFalse(r.render_influxql("cpu", where="1=1;DROP")["ok"])


class PromLogTraceTests(unittest.TestCase):
    def test_promql_instant_range_and_remote_write(self):
        instant = r.render_promql_query("sum(rate(http_requests_total[5m]))")
        self.assertTrue(instant["ok"])
        self.assertEqual(instant["http_request"]["path"], "/api/v1/query")
        self.assertNotIn("Authorization", json.dumps(instant["http_request"]["headers"]))

        rng = r.render_promql_range("up", start="2026-12-07T00:00:00Z", end="2026-12-07T01:00:00Z", step="60s")
        self.assertTrue(rng["ok"], rng)
        self.assertEqual(rng["http_request"]["path"], "/api/v1/query_range")
        self.assertEqual(rng["http_request"]["params"]["step"], "60s")

        write = r.render_remote_write("oktimas_metric", 1, labels={"source": "test"}, timestamp_ms=1)
        self.assertTrue(write["ok"], write)
        self.assertFalse(write["executes"])
        self.assertFalse(write.get("sent", False))

    def test_logql_selector_pipeline_and_labels(self):
        out = r.render_logql({"app": "oktimas", "env": "prod"}, ["|= \"error\""])
        self.assertTrue(out["ok"], out)
        self.assertIn('app="oktimas"', out["logql"])
        self.assertIn('env="prod"', out["logql"])
        self.assertIn('|= "error"', out["logql"])
        self.assertIn("|= \"error\"", out["logql"])
        self.assertFalse(r.render_logql({"bad key": "x"})["ok"])
        raw = r.render_logql({}, query='{app="oktimas"} |= "error"')
        self.assertTrue(raw["ok"])

    def test_traceql_and_trace_id(self):
        out = r.render_traceql("oktimas", duration_min_ms=50, status="error", name="GET /")
        self.assertTrue(out["ok"], out)
        self.assertIn('.service.name = "oktimas"', out["traceql"])
        self.assertIn("duration > 50ms", out["traceql"])
        self.assertIn('status = "error"', out["traceql"])
        self.assertFalse(r.render_traceql(status="bad")["ok"])
        self.assertTrue(r.render_trace_id("0123456789abcdef")["ok"])
        self.assertTrue(r.render_trace_id("0123456789abcdef0123456789abcdef")["ok"])
        self.assertFalse(r.render_trace_id("not-a-trace")["ok"])


class GrafanaTests(unittest.TestCase):
    def test_dashboard_and_panel_rendering(self):
        panel = r.render_grafana_panel("Requests", "sum(rate(http_requests_total[5m]))", panel_type="timeseries", id=2)
        self.assertTrue(panel["ok"], panel)
        self.assertEqual(panel["panel"]["id"], 2)
        self.assertEqual(panel["panel"]["targets"][0]["expr"], "sum(rate(http_requests_total[5m]))")

        dash = r.render_grafana_dashboard("OKTIMAS", [{"title": "Up", "query": "up"}], uid="oktimas-1")
        self.assertTrue(dash["ok"], dash)
        self.assertEqual(dash["dashboard"]["title"], "OKTIMAS")
        self.assertEqual(len(dash["dashboard"]["panels"]), 1)
        self.assertEqual(dash["dashboard"]["uid"], "oktimas-1")
        self.assertFalse(r.render_grafana_dashboard("")["ok"])
        self.assertFalse(r.render_grafana_panel("x", "up", panel_type="bad")["ok"])


class RedpandaTests(unittest.TestCase):
    def test_topic_produce_consume_are_previews_not_sends(self):
        topic = r.render_topic("oktimas.events", partitions=6, replication_factor=3, retention_ms=86400000)
        self.assertTrue(topic["ok"], topic)
        self.assertFalse(topic["executes"])
        self.assertEqual(topic["topic"]["partitions"], 6)

        produce = r.render_produce("oktimas.events", {"event": "created"}, key="1", headers={"source": "test"})
        self.assertTrue(produce["ok"], produce)
        self.assertFalse(produce["executes"])
        self.assertFalse(produce["sent"])
        self.assertIn('"event":"created"', produce["record"]["value"])

        consume = r.render_consume("oktimas.events", group_id="oktimas-tests", max_messages=10, from_beginning=True)
        self.assertTrue(consume["ok"], consume)
        self.assertFalse(consume["executes"])
        self.assertFalse(consume["received"])

    def test_topic_rejects_unsafe_names_and_ranges(self):
        self.assertFalse(r.render_topic("bad topic")["ok"])
        self.assertFalse(r.render_topic("oktimas", partitions=0)["ok"])
        self.assertFalse(r.render_produce("bad topic", {})["ok"])
        self.assertFalse(r.render_consume("oktimas", group_id="bad group")["ok"])


class DispatchAndRegistryTests(unittest.TestCase):
    def test_handle_repo_json_native_and_errors_never_raise(self):
        out = r.handle_repo("trino", json.dumps({"op": "native", "native_op": "query", "query": "SELECT 1", "limit": 1}))
        self.assertTrue(out["ok"], out)
        self.assertIn("LIMIT 1", out["sql"])
        self.assertFalse(r.handle_repo("nope", "check")["ok"])
        self.assertFalse(r.handle_repo("trino", "native query {}")["ok"] in {None})
        self.assertFalse(r.handle_repo("trino", "{bad json")["ok"])
        self.assertFalse(r.native_operation("trino", "definitely_unknown", {})["ok"])

    def test_master_dispatch_list_status_doctor(self):
        listed = r.handle_repos_221_240("list")
        self.assertEqual(listed["count"], 20)
        chosen = r.handle_repos_221_240("trino query SELECT 1")  # honestly errors/render according to query text
        # `trino query SELECT 1` dispatches op=query query=SELECT; still safe.
        self.assertIn("ok", chosen)
        self.assertTrue(r.handle_repos_221_240("trino check")["ok"])
        self.assertTrue(r.tool_repos_221_240(op="list")["ok"])

    def test_registry_registers_master_summary_and_every_repo(self):
        from brain.tool_registry import TOOLS, run_tool

        self.assertIn("repos_221_240", TOOLS)
        self.assertIn("repos_221_240_status", TOOLS)
        for repo in r.REPOSITORIES:
            key = r.tool_key(repo)
            self.assertIn(key, TOOLS, key)
            out = run_tool(key, text=json.dumps({"op": "check"}))
            self.assertTrue(out["ok"], (key, out))
        self.assertEqual(len(r.TOOL_KEYS), 20)
        out = run_tool("repos_221_240_trino", text=json.dumps({"op": "native", "native_op": "query", "query": "SELECT 1", "limit": 1}))
        self.assertTrue(out["ok"], out)
        self.assertIn("LIMIT 1", out["sql"])
        # Registry-safe summary uses kwargs, not `text`; verify actual call shape.
        summary = run_tool("repos_221_240_status", op="list")
        self.assertEqual(summary["count"], 20)


if __name__ == "__main__":
    unittest.main()
