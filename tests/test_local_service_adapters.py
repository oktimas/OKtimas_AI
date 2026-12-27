import unittest
from unittest.mock import patch

from brain import local_service_adapters as adapters


class LocalServiceAdapterTests(unittest.TestCase):
    def test_info_reports_license_and_does_not_make_request(self):
        info = adapters.airflow_tool(op="info")
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertFalse(info["source_vendored"])
        self.assertEqual(info["network_scope"], "loopback only; redirects and credentials are disabled")

    def test_external_host_and_url_credentials_are_rejected(self):
        for url in (
            "https://airflow.example",
            "http://user:secret@127.0.0.1:8080",
            "http://192.168.1.8:8080",
        ):
            with self.subTest(url=url), self.assertRaises(PermissionError):
                adapters.airflow_tool(op="health", base_url=url)

    def test_airflow_trigger_needs_approval_before_request(self):
        with patch.object(adapters, "_request_json") as request:
            with self.assertRaises(PermissionError):
                adapters.airflow_tool(op="trigger_dag", dag_id="daily")
        request.assert_not_called()

    def test_approved_airflow_trigger_uses_encoded_id_and_conf(self):
        with patch.object(adapters, "_request_json", return_value={"state": "queued"}) as request:
            result = adapters.airflow_tool(
                op="trigger_dag",
                dag_id="daily/jobs",
                run_id="manual-1",
                conf={"safe": True},
                approved=True,
            )
        self.assertEqual(result["state"], "queued")
        args = request.call_args
        self.assertEqual(args.args[0], "http://127.0.0.1:8080/api/v1/dags/daily%2Fjobs/dagRuns")
        self.assertEqual(args.kwargs["method"], "POST")
        self.assertEqual(args.kwargs["payload"], {"conf": {"safe": True}, "dag_run_id": "manual-1"})

    def test_airflow_reads_dag_runs_and_task_instances_with_bounded_paths(self):
        with patch.object(adapters, "_request_json", return_value={"task_instances": []}) as request:
            adapters.airflow_tool(op="list_dags", limit=20)
            self.assertEqual(
                request.call_args.args[0],
                "http://127.0.0.1:8080/api/v1/dags?limit=20",
            )
            adapters.airflow_tool(op="list_dag_runs", dag_id="daily/jobs", limit=10)
            self.assertEqual(
                request.call_args.args[0],
                "http://127.0.0.1:8080/api/v1/dags/daily%2Fjobs/dagRuns?limit=10",
            )
            adapters.airflow_tool(
                op="list_task_instances",
                dag_id="daily",
                dag_run_id="manual/run",
                limit=5,
            )
            self.assertEqual(
                request.call_args.args[0],
                "http://127.0.0.1:8080/api/v1/dags/daily/dagRuns/manual%2Frun/taskInstances?limit=5",
            )
            adapters.airflow_tool(
                op="get_task_instance",
                dag_id="daily",
                dag_run_id="manual-1",
                task_id="load/data",
            )
        self.assertEqual(
            request.call_args.args[0],
            "http://127.0.0.1:8080/api/v1/dags/daily/dagRuns/manual-1/taskInstances/load%2Fdata",
        )

    def test_airflow_list_limit_and_required_ids_are_validated(self):
        with patch.object(adapters, "_request_json") as request:
            with self.assertRaises(ValueError):
                adapters.airflow_tool(op="list_dags", limit=101)
            with self.assertRaises(ValueError):
                adapters.airflow_tool(op="list_dag_runs", dag_id="daily", limit=True)
            with self.assertRaises(ValueError):
                adapters.airflow_tool(op="get_task_instance", dag_id="daily")
        request.assert_not_called()

    def test_debezium_mutations_require_approval(self):
        with patch.object(adapters, "_request_json") as request:
            with self.assertRaises(PermissionError):
                adapters.debezium_tool(
                    op="create_connector", payload={"name": "inventory"}
                )
            with self.assertRaises(PermissionError):
                adapters.debezium_tool(op="delete_connector", connector_id="inventory")
        request.assert_not_called()

    def test_clickhouse_blocks_writes_and_requires_approval(self):
        with patch.object(adapters, "_open_raw") as request:
            with self.assertRaises(PermissionError):
                adapters.clickhouse_tool(op="query", sql="SELECT 1")
            blocked = (
                "DROP TABLE t",
                "SELECT * FROM url('https://bad')",
                "SELECT * FROM file('/etc/passwd')",
                "SELECT * FROM remote('host:9000', 'db', 'table')",
                "SELECT * FROM s3Cluster('cluster', 'bucket', 'key', 'CSV')",
                "SELECT * FROM executable('cmd', 'TabSeparated', 'x UInt8')",
                "SELECT 1 INTO OUTFILE '/tmp/result'",
                "SELECT * FROM generateRandom('x UInt8')",
            )
            for sql in blocked:
                with self.subTest(sql=sql), self.assertRaises(PermissionError):
                    adapters.clickhouse_tool(op="query", sql=sql, approved=True)
        request.assert_not_called()

    def test_clickhouse_read_query_is_bounded_and_sent_to_loopback(self):
        with patch.object(adapters, "_open_raw", return_value="1\n") as request:
            result = adapters.clickhouse_tool(
                op="query", sql="SELECT 1", approved=True
            )
        self.assertEqual(result, "1\n")
        self.assertEqual(
            request.call_args.args[0].full_url,
            "http://127.0.0.1:8123/?readonly=1&max_execution_time=5",
        )
        self.assertEqual(request.call_args.args[0].data, b"SELECT 1")

    def test_unknown_operations_fail_closed(self):
        with self.assertRaises(ValueError):
            adapters.airflow_tool(op="arbitrary")

    def test_prometheus_query_requires_approval_and_is_url_encoded(self):
        with patch.object(adapters, "_request_json", return_value={"status": "success"}) as request:
            with self.assertRaises(PermissionError):
                adapters.prometheus_tool(op="query", sql="up")
            request.assert_not_called()
            result = adapters.prometheus_tool(
                op="query", sql='up{job="api"}', approved=True
            )
        self.assertEqual(result["status"], "success")
        self.assertIn("query=up%7Bjob%3D%22api%22%7D", request.call_args.args[0])

    def test_opa_policy_path_is_constrained_and_evaluation_approved(self):
        with patch.object(adapters, "_request_json", return_value={"result": True}) as request:
            with self.assertRaises(PermissionError):
                adapters.opa_service_tool(
                    op="evaluate",
                    policy_path="v1/data/oktimas/allow",
                    input_data={"user": "agent"},
                )
            with self.assertRaises(ValueError):
                adapters.opa_service_tool(
                    op="evaluate",
                    policy_path="../../admin",
                    approved=True,
                )
            result = adapters.opa_service_tool(
                op="evaluate",
                policy_path="/v1/data/oktimas/allow",
                input_data={"user": "agent"},
                approved=True,
            )
        self.assertEqual(result, {"result": True})
        self.assertEqual(request.call_args.kwargs["method"], "POST")
        self.assertEqual(request.call_args.kwargs["payload"], {"input": {"user": "agent"}})

    def test_hashicorp_vault_health_is_local_and_reports_non_active_states(self):
        info = adapters.hashicorp_vault_service_tool(op="info")
        self.assertIn("BUSL-1.1", info["license"])
        self.assertEqual(info["network_scope"], "loopback only; redirects and credentials are disabled")
        with patch.object(
            adapters, "_request_json", return_value={"sealed": True, "initialized": True}
        ) as request:
            result = adapters.hashicorp_vault_service_tool(op="health")
        self.assertTrue(result["sealed"])
        self.assertEqual(
            request.call_args.args[0],
            "http://127.0.0.1:8200/v1/sys/health?standbyok=true&perfstandbyok=true&activecode=200&standbycode=200&perfstandbycode=200&sealedcode=200&uninitcode=200&drsecondarycode=200",
        )

    def test_sglang_lists_models_and_runs_bounded_local_chat(self):
        messages = [{"role": "user", "content": "Summarize this local note."}]
        with patch.object(adapters, "_request_json", return_value={"choices": []}) as request:
            result = adapters.sglang_tool(op="models")
            self.assertEqual(result, {"choices": []})
            self.assertEqual(request.call_args.kwargs["method"], "GET")
            self.assertEqual(request.call_args.args[0], "http://127.0.0.1:30000/v1/models")

            adapters.sglang_tool(
                op="chat",
                model="local-model",
                messages=messages,
                max_tokens=128,
            )
            self.assertEqual(
                request.call_args.kwargs["payload"],
                {
                    "model": "local-model",
                    "messages": messages,
                    "max_tokens": 128,
                    "stream": False,
                },
            )
            adapters.sglang_tool(
                op="generate",
                model="local-model",
                prompt="Complete this local prompt.",
                max_tokens=64,
            )
        self.assertEqual(request.call_args.kwargs["method"], "POST")
        self.assertEqual(
            request.call_args.kwargs["payload"],
            {
                "model": "local-model",
                "prompt": "Complete this local prompt.",
                "max_tokens": 64,
                "stream": False,
            },
        )

    def test_sglang_rejects_bad_chat_input_before_request(self):
        with patch.object(adapters, "_request_json") as request:
            with self.assertRaises(ValueError):
                adapters.sglang_tool(
                    op="chat",
                    model="local-model",
                    messages=[{"role": [], "content": "bad"}],
                )
            with self.assertRaises(ValueError):
                adapters.sglang_tool(
                    op="generate",
                    model="local-model",
                    prompt="hello",
                    max_tokens=adapters._MAX_SGLANG_COMPLETION_TOKENS + 1,
                )
            with self.assertRaises(ValueError):
                adapters.sglang_tool(
                    op="generate",
                    model="local-model",
                    prompt="x" * (adapters._MAX_SGLANG_PROMPT_CHARS + 1),
                )
            with self.assertRaises(ValueError):
                adapters.sglang_tool(
                    op="chat",
                    model="local-model",
                    messages=[{"role": "user", "content": "x" * (adapters._MAX_SGLANG_PROMPT_CHARS + 1)}],
                )
            with self.assertRaises(PermissionError):
                adapters.sglang_tool(
                    op="generate",
                    model="local-model",
                    prompt="hello",
                    base_url="http://model-host:30000",
                )
        request.assert_not_called()

    def test_rasa_parses_bounded_text_on_loopback(self):
        response = {"intent": {"name": "greet"}, "entities": []}
        with patch.object(adapters, "_request_json", return_value=response) as request:
            result = adapters.rasa_tool(op="parse", text="  hello  ")
            self.assertEqual(result, response)
        self.assertEqual(request.call_args.args[0], "http://127.0.0.1:5005/model/parse")
        self.assertEqual(request.call_args.kwargs["method"], "POST")
        self.assertEqual(request.call_args.kwargs["payload"], {"text": "hello"})

    def test_rasa_rejects_oversized_text_and_remote_service(self):
        with patch.object(adapters, "_request_json") as request:
            with self.assertRaises(ValueError):
                adapters.rasa_tool(
                    op="parse",
                    text="x" * (adapters._MAX_RASA_TEXT_CHARS + 1),
                )
            with self.assertRaises(PermissionError):
                adapters.rasa_tool(
                    op="parse",
                    text="hello",
                    base_url="http://rasa-host:5005",
                )
        request.assert_not_called()


if __name__ == "__main__":
    unittest.main()
