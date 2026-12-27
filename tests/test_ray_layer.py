"""Ray layer tests (repo #25 / #40-nayi, Wave 37, Apache-2.0 port).
Offline + deterministic: state/audit tmp mein, zero network.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import ray_layer as ray


class RayCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        base = Path(self.tmp.name)
        self._saved = {k: os.environ.get(k) for k in (
            "OKTIMAS_RAY_STATE",
            "OKTIMAS_RAY_AUDIT_LOG")}
        os.environ["OKTIMAS_RAY_STATE"] = str(base / "ray_state.json")
        os.environ["OKTIMAS_RAY_AUDIT_LOG"] = str(base / "ray_audit.jsonl")

    def _restore(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


class TaskTests(RayCase):
    def test_add_task(self):
        out = ray.tool_ray(op="task_add", name="train-task",
                            func="train_model", num_cpus=2, num_gpus=1, memory=4096)
        self.assertIn("train-task", out)
        self.assertIn("train_model", out)

    def test_add_task_bad_params(self):
        out = ray.tool_ray(op="task_add", name="", func="train_model",
                            num_cpus=2)
        self.assertIn("❌", out)

    def test_add_task_empty_func(self):
        out = ray.tool_ray(op="task_add", name="task1", func="",
                            num_cpus=2)
        self.assertIn("❌", out)

    def test_list_tasks(self):
        ray.tool_ray(op="task_add", name="list-task",
                      func="predict", num_cpus=1)
        out = ray.tool_ray(op="tasks")
        self.assertIn("list-task", out)

    def test_show_task(self):
        ray.tool_ray(op="task_add", name="show-task",
                      func="preprocess", num_cpus=4, num_gpus=0, memory=8192)
        out = ray.tool_ray(op="task_show", name="show-task")
        self.assertIn("show-task", out)
        self.assertIn("preprocess", out)

    def test_show_missing_task(self):
        out = ray.tool_ray(op="task_show", name="ghost-task")
        self.assertIn("❌", out)

    def test_remove_task(self):
        ray.tool_ray(op="task_add", name="remove-task",
                      func="cleanup", num_cpus=1)
        out = ray.tool_ray(op="task_remove", name="remove-task")
        self.assertIn("removed", out)

    def test_remove_missing_task(self):
        out = ray.tool_ray(op="task_remove", name="ghost-task")
        self.assertIn("❌", out)


class ActorTests(RayCase):
    def test_add_actor(self):
        out = ray.tool_ray(op="actor_add", name="model-actor",
                            class_name="ModelActor", num_cpus=2, num_gpus=1)
        self.assertIn("model-actor", out)
        self.assertIn("ModelActor", out)

    def test_add_actor_bad_params(self):
        out = ray.tool_ray(op="actor_add", name="", class_name="Actor",
                            num_cpus=1)
        self.assertIn("❌", out)

    def test_list_actors(self):
        ray.tool_ray(op="actor_add", name="list-actor",
                      class_name="Actor", num_cpus=1)
        out = ray.tool_ray(op="actors")
        self.assertIn("list-actor", out)

    def test_show_actor(self):
        ray.tool_ray(op="actor_add", name="show-actor",
                      class_name="Trainer", num_cpus=4, num_gpus=2)
        out = ray.tool_ray(op="actor_show", name="show-actor")
        self.assertIn("show-actor", out)
        self.assertIn("Trainer", out)

    def test_show_missing_actor(self):
        out = ray.tool_ray(op="actor_show", name="ghost-actor")
        self.assertIn("❌", out)

    def test_remove_actor(self):
        ray.tool_ray(op="actor_add", name="remove-actor",
                      class_name="Worker", num_cpus=1)
        out = ray.tool_ray(op="actor_remove", name="remove-actor")
        self.assertIn("removed", out)

    def test_remove_missing_actor(self):
        out = ray.tool_ray(op="actor_remove", name="ghost-actor")
        self.assertIn("❌", out)


class ObjectStoreTests(RayCase):
    def test_put_object(self):
        out = ray.tool_ray(op="object_put", object_id="obj-1",
                            size_mb=100, ttl=3600)
        self.assertIn("obj-1", out)
        self.assertIn("100", out)

    def test_put_object_bad_params(self):
        out = ray.tool_ray(op="object_put", object_id="", size_mb=100)
        self.assertIn("❌", out)

    def test_list_objects(self):
        ray.tool_ray(op="object_put", object_id="list-obj",
                      size_mb=50)
        out = ray.tool_ray(op="objects")
        self.assertIn("list-obj", out)

    def test_get_object(self):
        ray.tool_ray(op="object_put", object_id="get-obj",
                      size_mb=200)
        out = ray.tool_ray(op="object_get", object_id="get-obj")
        self.assertIn("get-obj", out)
        self.assertIn("200", out)

    def test_get_missing_object(self):
        out = ray.tool_ray(op="object_get", object_id="ghost-obj")
        self.assertIn("❌", out)

    def test_remove_object(self):
        ray.tool_ray(op="object_put", object_id="remove-obj",
                      size_mb=50)
        out = ray.tool_ray(op="object_remove", object_id="remove-obj")
        self.assertIn("removed", out)

    def test_remove_missing_object(self):
        out = ray.tool_ray(op="object_remove", object_id="ghost-obj")
        self.assertIn("❌", out)


class ClusterTests(RayCase):
    def test_add_node(self):
        out = ray.tool_ray(op="cluster_add", node_id="node-1",
                            cpus=8, gpus=2, memory=32768)
        self.assertIn("node-1", out)
        self.assertIn("8", out)

    def test_list_cluster(self):
        ray.tool_ray(op="cluster_add", node_id="node-1",
                      cpus=8, gpus=2, memory=32768)
        out = ray.tool_ray(op="cluster")
        self.assertIn("node-1", out)

    def test_remove_node(self):
        ray.tool_ray(op="cluster_add", node_id="node-1",
                      cpus=8, gpus=2, memory=32768)
        out = ray.tool_ray(op="cluster_remove", node_id="node-1")
        self.assertIn("removed", out)

    def test_remove_missing_node(self):
        out = ray.tool_ray(op="cluster_remove", node_id="ghost-node")
        self.assertIn("❌", out)


class ServeTuneRLlibDataTests(RayCase):
    def test_serve_add(self):
        out = ray.tool_ray(op="serve_add", deployment="api-deploy",
                            route="/predict", num_replicas=3)
        self.assertIn("api-deploy", out)
        self.assertIn("3", out)

    def test_serve_add_bad(self):
        out = ray.tool_ray(op="serve_add", deployment="",
                            route="/predict")
        self.assertIn("❌", out)

    def test_list_serve(self):
        ray.tool_ray(op="serve_add", deployment="deploy-1",
                      route="/api", num_replicas=2)
        out = ray.tool_ray(op="serve")
        self.assertIn("deploy-1", out)

    def test_tune_add(self):
        out = ray.tool_ray(op="tune_add", experiment="exp-1",
                            search_space='{"lr": [0.01, 0.001]}',
                            num_samples=50)
        self.assertIn("exp-1", out)
        self.assertIn("50", out)

    def test_list_tune(self):
        ray.tool_ray(op="tune_add", experiment="tune-1",
                      search_space='{}', num_samples=10)
        out = ray.tool_ray(op="tune")
        self.assertIn("tune-1", out)

    def test_rllib_add(self):
        out = ray.tool_ray(op="rllib_add", algorithm="PPO",
                            env="CartPole-v1", num_workers=4)
        self.assertIn("PPO", out)
        self.assertIn("CartPole-v1", out)

    def test_list_rllib(self):
        ray.tool_ray(op="rllib_add", algorithm="DQN",
                      env="Breakout-v0", num_workers=2)
        out = ray.tool_ray(op="rllib")
        self.assertIn("DQN", out)

    def test_data_add(self):
        out = ray.tool_ray(op="data_add", dataset="train-ds",
                            path="/data/train.parquet", fmt="parquet")
        self.assertIn("train-ds", out)
        self.assertIn("parquet", out)

    def test_list_data(self):
        ray.tool_ray(op="data_add", dataset="data-1",
                      path="/data/x.csv", fmt="csv")
        out = ray.tool_ray(op="data")
        self.assertIn("data-1", out)


class StatsReportTests(RayCase):
    def test_stats(self):
        ray.tool_ray(op="task_add", name="stats-task",
                      func="fn", num_cpus=1)
        out = ray.tool_ray(op="stats")
        self.assertIn("tasks", out.lower())

    def test_report(self):
        ray.tool_ray(op="task_add", name="report-task",
                      func="fn", num_cpus=1)
        out = ray.tool_ray(op="report")
        self.assertIn("tasks", out.lower())

    def test_clean_dry(self):
        out = ray.tool_ray(op="clean")
        self.assertIn("DRY-RUN", out)

    def test_clean_confirm(self):
        ray.tool_ray(op="task_add", name="clean-task",
                      func="fn", num_cpus=1)
        out = ray.tool_ray(op="clean", confirm="yes")
        self.assertIn("tasks_dropped", out)


class DispatcherTests(RayCase):
    def test_non_prefix(self):
        self.assertIsNone(ray.handle_ray_command("vllm check"))
        self.assertIsNone(ray.handle_ray_command("llama_cpp check"))

    def test_ray_route(self):
        self.assertIn("RAY LAYER", ray.handle_ray_command("ray"))

    def test_tasks_route(self):
        self.assertIn("TASKS", ray.handle_ray_command("ray tasks"))

    def test_task_add_route(self):
        self.assertIn("add kiya", ray.handle_ray_command(
            "ray task add route-train train_fn 2 1 4096").lower())

    def test_actor_add_route(self):
        self.assertIn("add kiya", ray.handle_ray_command(
            "ray actor add route-actor ModelActor 2 1").lower())

    def test_object_put_route(self):
        self.assertIn("put kiya", ray.handle_ray_command(
            "ray object put obj-route 100 3600").lower())

    def test_cluster_add_route(self):
        self.assertIn("add kiya", ray.handle_ray_command(
            "ray cluster add node-route 8 2 32768").lower())

    def test_serve_add_route(self):
        self.assertIn("add kiya", ray.handle_ray_command(
            "ray serve add deploy-route /api 2").lower())

    def test_tune_add_route(self):
        self.assertIn("add kiya", ray.handle_ray_command(
            "ray tune add tune-route '{}' 10").lower())

    def test_rllib_add_route(self):
        self.assertIn("add kiya", ray.handle_ray_command(
            "ray rllib add PPO CartPole-v1 4").lower())

    def test_data_add_route(self):
        self.assertIn("add kiya", ray.handle_ray_command(
            "ray data add ds-route /data/x.parquet parquet").lower())

    def test_stats_route(self):
        self.assertIn("tasks", ray.handle_ray_command("ray stats"))

    def test_report_route(self):
        self.assertIn("tasks", ray.handle_ray_command("ray report"))

    def test_clean_route(self):
        self.assertIn("DRY-RUN", ray.handle_ray_command("ray clean"))

    def test_unknown_sub(self):
        self.assertIn("ray ops", ray.handle_ray_command("ray bogus"))


class NeverRaisesTests(RayCase):
    def test_never_raises(self):
        for kw in ({"op": "task_show", "name": "ghost"},
                   {"op": "actor_show", "name": "ghost"},
                   {"op": "object_get", "object_id": "ghost"}):
            out = ray.tool_ray(**kw)
            self.assertIn("❌", out)


if __name__ == "__main__":
    unittest.main()
