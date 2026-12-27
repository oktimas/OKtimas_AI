import unittest
from unittest.mock import MagicMock, patch

from brain import postgresql_integration as postgres
from brain import redis_integration as redis_adapter


class PostgreSQLToolTests(unittest.TestCase):
    def setUp(self):
        self.connection = MagicMock()
        self.cursor = self.connection.cursor.return_value.__enter__.return_value
        self.cursor.description = [("answer",)]
        self.cursor.fetchmany.return_value = [(42,)]
        self.fake_driver = MagicMock()
        self.fake_driver.connect.return_value = self.connection

    def test_query_requires_approval_before_connecting(self):
        with patch.object(postgres, "psycopg2", self.fake_driver), patch.object(
            postgres, "_POSTGRESQL_AVAILABLE", True
        ):
            with self.assertRaises(PermissionError):
                postgres.postgresql_tool(op="query", sql="SELECT 1")
        self.fake_driver.connect.assert_not_called()

    def test_query_is_local_read_only_and_parameterized(self):
        with (
            patch.object(postgres, "psycopg2", self.fake_driver),
            patch.object(postgres, "_POSTGRESQL_AVAILABLE", True),
        ):
            result = postgres.postgresql_tool(
                op="query",
                sql="SELECT answer FROM sample WHERE id = %s",
                params=[7],
                approved=True,
            )
        self.assertEqual(result["rows"], [{"answer": 42}])
        self.connection.set_session.assert_called_once_with(readonly=True, autocommit=False)
        self.fake_driver.connect.assert_called_once_with(
            host="127.0.0.1",
            port=5432,
            dbname="postgres",
            user="postgres",
            connect_timeout=5,
        )
        self.cursor.execute.assert_any_call(
            "SELECT answer FROM sample WHERE id = %s", [7]
        )
        self.cursor.execute.assert_any_call(
            "SELECT set_config('statement_timeout', %s, true)", ("5000ms",)
        )
        self.connection.rollback.assert_called_once_with()
        self.connection.close.assert_called_once_with()

    def test_query_inputs_are_bounded_before_connecting(self):
        with (
            patch.object(postgres, "psycopg2", self.fake_driver),
            patch.object(postgres, "_POSTGRESQL_AVAILABLE", True),
        ):
            for kwargs in (
                {"sql": "SELECT 1", "limit": True},
                {"sql": "SELECT 1", "params": [object()]},
                {"sql": "SELECT 1", "params": ["x" * 65_537]},
                {"sql": "SELECT " + "x" * 16_384},
            ):
                with self.subTest(kwargs=kwargs), self.assertRaises((ValueError, PermissionError)):
                    postgres.postgresql_tool(op="query", approved=True, **kwargs)
        self.fake_driver.connect.assert_not_called()

    def test_remote_and_mutating_queries_are_blocked(self):
        with (
            patch.object(postgres, "psycopg2", self.fake_driver),
            patch.object(postgres, "_POSTGRESQL_AVAILABLE", True),
        ):
            with self.assertRaises(PermissionError):
                postgres.postgresql_tool(
                    op="query", sql="SELECT 1", approved=True, host="db.example"
                )
            with self.assertRaises(PermissionError):
                postgres.postgresql_tool(
                    op="query", sql="DELETE FROM sample", approved=True
                )
            for sql in (
                "SELECT pg_read_file('/etc/passwd')",
                "SELECT lo_export(1, '/tmp/out')",
                "SELECT dblink('host=example', 'SELECT 1')",
                "SELECT pg_advisory_xact_lock(42)",
                "SELECT pg_notify('channel', 'payload')",
            ):
                with self.subTest(sql=sql), self.assertRaises(PermissionError):
                    postgres.postgresql_tool(op="query", sql=sql, approved=True)
        self.fake_driver.connect.assert_not_called()

    def test_timescaledb_inspection_delegates_to_approval_gated_query(self):
        with patch.object(postgres, "postgresql_tool", return_value={"rows": []}) as pg_tool:
            result = postgres.timescaledb_tool(op="extension_info")
        self.assertEqual(result, {"rows": []})
        self.assertEqual(pg_tool.call_args.kwargs["approved"], False)
        with patch.object(postgres, "postgresql_tool") as pg_tool:
            postgres.timescaledb_tool(op="extension_info", approved=True)
        self.assertEqual(pg_tool.call_args.kwargs["approved"], True)

    def test_timescaledb_hypertable_listing_is_approved_and_bounded(self):
        with patch.object(postgres, "_read_only_query", return_value={"rows": []}) as query:
            with self.assertRaises(PermissionError):
                postgres.timescaledb_tool(op="list_hypertables")
            query.assert_not_called()
            result = postgres.timescaledb_tool(op="list_hypertables", approved=True)
        self.assertEqual(result, {"rows": []})
        self.assertEqual(
            query.call_args.args[0],
            "SELECT hypertable_schema, hypertable_name "
            "FROM timescaledb_information.hypertables "
            "ORDER BY hypertable_schema, hypertable_name",
        )
        self.assertEqual(query.call_args.kwargs["limit"], 100)


class RedisToolTests(unittest.TestCase):
    def setUp(self):
        self.fake_redis_module = MagicMock()
        self.client = self.fake_redis_module.Redis.return_value

    def test_data_access_requires_approval_before_connecting(self):
        with patch.object(redis_adapter, "redis", self.fake_redis_module, create=True), patch.object(
            redis_adapter, "_REDIS_AVAILABLE", True
        ):
            with self.assertRaises(PermissionError):
                redis_adapter.redis_tool(op="get", key="profile")
        self.fake_redis_module.Redis.assert_not_called()

    def test_get_uses_namespaced_key_and_parses_json(self):
        self.client.get.return_value = '{"ok":true}'
        with patch.object(redis_adapter, "redis", self.fake_redis_module, create=True), patch.object(
            redis_adapter, "_REDIS_AVAILABLE", True
        ):
            result = redis_adapter.redis_tool(op="get", key="profile", approved=True)
        self.assertEqual(result["value"], {"ok": True})
        self.client.get.assert_called_once_with("oktimas:oktimas:profile")

    def test_set_is_json_encoded_with_ttl_and_approval(self):
        with patch.object(redis_adapter, "redis", self.fake_redis_module, create=True), patch.object(
            redis_adapter, "_REDIS_AVAILABLE", True
        ):
            result = redis_adapter.redis_tool(
                op="set", key="profile", value={"ok": True}, approved=True
            )
        self.assertTrue(result["stored"])
        self.client.set.assert_called_once_with(
            "oktimas:oktimas:profile", '{"ok":true}', ex=3600
        )

    def test_set_rejects_non_finite_json_before_client_creation(self):
        with patch.object(redis_adapter, "redis", self.fake_redis_module, create=True), patch.object(
            redis_adapter, "_REDIS_AVAILABLE", True
        ):
            with self.assertRaisesRegex(ValueError, "finite numbers"):
                redis_adapter.redis_tool(
                    op="set", key="profile", value=float("nan"), approved=True
                )
        self.fake_redis_module.Redis.assert_not_called()

    def test_get_rejects_oversized_existing_values(self):
        self.client.get.return_value = "x" * (1_048_576 + 1)
        with patch.object(redis_adapter, "redis", self.fake_redis_module, create=True), patch.object(
            redis_adapter, "_REDIS_AVAILABLE", True
        ):
            with self.assertRaisesRegex(ValueError, "1 MiB read limit"):
                redis_adapter.redis_tool(op="get", key="large", approved=True)

    def test_delete_is_approval_gated(self):
        self.client.delete.return_value = 1
        with patch.object(redis_adapter, "redis", self.fake_redis_module, create=True), patch.object(
            redis_adapter, "_REDIS_AVAILABLE", True
        ):
            result = redis_adapter.redis_tool(
                op="delete", key="profile", approved=True
            )
        self.assertTrue(result["deleted"])
        self.client.delete.assert_called_once_with("oktimas:oktimas:profile")

    def test_bad_namespace_fails_before_client_creation(self):
        with patch.object(redis_adapter, "redis", self.fake_redis_module, create=True), patch.object(
            redis_adapter, "_REDIS_AVAILABLE", True
        ):
            with self.assertRaises(ValueError):
                redis_adapter.redis_tool(
                    op="get", namespace="../outside", key="k", approved=True
                )
        self.fake_redis_module.Redis.assert_not_called()


if __name__ == "__main__":
    unittest.main()
