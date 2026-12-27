"""mlflow layer tests (repo #30 / #45-nayi, Wave 42, Apache-2.0 port).
Offline + deterministic: state/audit tmp mein, zero network.
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import mlflow_layer as mlflow


class MlflowCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        base = Path(self.tmp.name)
        self._saved = {k: os.environ.get(k) for k in (
            "OKTIMAS_MLFLOW_STATE",
            "OKTIMAS_MLFLOW_AUDIT_LOG")}
        os.environ["OKTIMAS_MLFLOW_STATE"] = str(base / "mlflow_state.json")
        os.environ["OKTIMAS_MLFLOW_AUDIT_LOG"] = str(base / "mlflow_audit.jsonl")

    def _restore(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def _mk_exp(self, name="exp"):
        mlflow.tool_mlflow(op="experiment_add", name=name)

    def _mk_run(self, exp="exp", run="run-1"):
        mlflow.tool_mlflow(op="experiment_add", name=exp)
        mlflow.tool_mlflow(op="run_add", experiment_name=exp, run_name=run)


class ExperimentTests(MlflowCase):
    def test_add_experiment(self):
        out = mlflow.tool_mlflow(op="experiment_add", name="my-exp",
                                 description="desc")
        self.assertIn("my-exp", out)
        self.assertIn("add kiya", out.lower())

    def test_add_experiment_bad_name(self):
        out = mlflow.tool_mlflow(op="experiment_add", name="")
        self.assertIn("❌", out)

    def test_add_experiment_duplicate(self):
        mlflow.tool_mlflow(op="experiment_add", name="dup-exp")
        out = mlflow.tool_mlflow(op="experiment_add", name="dup-exp")
        self.assertIn("❌", out)

    def test_add_experiment_bad_tags(self):
        out = mlflow.tool_mlflow(op="experiment_add", name="bad-tags",
                                 tags_json="nope")
        self.assertIn("❌", out)

    def test_list_experiments(self):
        mlflow.tool_mlflow(op="experiment_add", name="list-exp")
        out = mlflow.tool_mlflow(op="experiments")
        self.assertIn("list-exp", out)

    def test_show_experiment(self):
        mlflow.tool_mlflow(op="experiment_add", name="show-exp",
                           description="d")
        out = mlflow.tool_mlflow(op="experiment_show", name="show-exp")
        self.assertIn("show-exp", out)

    def test_show_missing_experiment(self):
        out = mlflow.tool_mlflow(op="experiment_show", name="ghost")
        self.assertIn("❌", out)

    def test_remove_experiment(self):
        mlflow.tool_mlflow(op="experiment_add", name="rm-exp")
        out = mlflow.tool_mlflow(op="experiment_remove", name="rm-exp")
        self.assertIn("removed", out)

    def test_remove_missing_experiment(self):
        out = mlflow.tool_mlflow(op="experiment_remove", name="ghost")
        self.assertIn("❌", out)


class RunTests(MlflowCase):
    def test_add_run(self):
        self._mk_exp()
        out = mlflow.tool_mlflow(op="run_add", experiment_name="exp",
                                 run_name="run-1", params_json='{"lr": 0.01}')
        self.assertIn("run-1", out)
        self.assertIn("add kiya", out.lower())

    def test_add_run_bad_experiment(self):
        out = mlflow.tool_mlflow(op="run_add", experiment_name="ghost",
                                 run_name="run-1")
        self.assertIn("❌", out)

    def test_add_run_empty_run_name(self):
        self._mk_exp()
        out = mlflow.tool_mlflow(op="run_add", experiment_name="exp",
                                 run_name="")
        self.assertIn("❌", out)

    def test_add_run_bad_params(self):
        self._mk_exp()
        out = mlflow.tool_mlflow(op="run_add", experiment_name="exp",
                                 run_name="run-1", params_json="bad")
        self.assertIn("❌", out)

    def test_add_run_duplicate(self):
        self._mk_run()
        out = mlflow.tool_mlflow(op="run_add", experiment_name="exp",
                                 run_name="run-1")
        self.assertIn("❌", out)

    def test_list_runs(self):
        self._mk_run()
        out = mlflow.tool_mlflow(op="runs", name="exp")
        self.assertIn("run-1", out)

    def test_list_runs_missing_experiment(self):
        out = mlflow.tool_mlflow(op="runs", name="ghost")
        self.assertIn("❌", out)

    def test_show_run(self):
        self._mk_run()
        out = mlflow.tool_mlflow(op="run_show", experiment_name="exp",
                                 run_name="run-1")
        self.assertIn("run-1", out)

    def test_show_missing_run(self):
        self._mk_exp()
        out = mlflow.tool_mlflow(op="run_show", experiment_name="exp",
                                 run_name="ghost")
        self.assertIn("❌", out)

    def test_stop_run(self):
        self._mk_run()
        out = mlflow.tool_mlflow(op="run_stop", experiment_name="exp",
                                 run_name="run-1")
        self.assertIn("FINISHED", out)

    def test_stop_missing_run(self):
        self._mk_exp()
        out = mlflow.tool_mlflow(op="run_stop", experiment_name="exp",
                                 run_name="ghost")
        self.assertIn("❌", out)


class MetricTests(MlflowCase):
    def test_log_metric(self):
        self._mk_run()
        out = mlflow.tool_mlflow(op="metric_log", experiment_name="exp",
                                 run_name="run-1", metric_name="acc",
                                 value=0.95, step=10)
        self.assertIn("log kiya", out.lower())

    def test_log_metric_bad_value(self):
        self._mk_run()
        out = mlflow.tool_mlflow(op="metric_log", experiment_name="exp",
                                 run_name="run-1", metric_name="acc",
                                 value="bad")
        self.assertIn("❌", out)

    def test_log_metric_missing_run(self):
        self._mk_exp()
        out = mlflow.tool_mlflow(op="metric_log", experiment_name="exp",
                                 run_name="ghost", metric_name="acc",
                                 value=1.0)
        self.assertIn("❌", out)

    def test_list_metrics(self):
        self._mk_run()
        mlflow.tool_mlflow(op="metric_log", experiment_name="exp",
                           run_name="run-1", metric_name="acc", value=0.9)
        out = mlflow.tool_mlflow(op="metric_list", experiment_name="exp",
                                 run_name="run-1")
        self.assertIn("METRICS", out)


class ParamCompareTests(MlflowCase):
    def test_param_compare(self):
        self._mk_exp()
        mlflow.tool_mlflow(op="run_add", experiment_name="exp",
                           run_name="a", params_json='{"lr": 0.1}')
        mlflow.tool_mlflow(op="run_add", experiment_name="exp",
                           run_name="b", params_json='{"lr": 0.2}')
        out = mlflow.tool_mlflow(op="params", experiment_name="exp")
        self.assertIn("PARAM COMPARE", out)
        self.assertIn("lr", out)

    def test_param_compare_empty(self):
        self._mk_exp()
        out = mlflow.tool_mlflow(op="params", experiment_name="exp")
        self.assertIn("❌", out)


class ArtifactTests(MlflowCase):
    def test_add_artifact(self):
        self._mk_run()
        out = mlflow.tool_mlflow(op="artifact_add", experiment_name="exp",
                                 run_name="run-1", artifact_name="log",
                                 path="/tmp/log.txt")
        self.assertIn("log", out)
        self.assertIn("add kiya", out.lower())

    def test_add_artifact_bad_path(self):
        self._mk_run()
        out = mlflow.tool_mlflow(op="artifact_add", experiment_name="exp",
                                 run_name="run-1", artifact_name="log",
                                 path="")
        self.assertIn("❌", out)

    def test_add_artifact_missing_run(self):
        self._mk_exp()
        out = mlflow.tool_mlflow(op="artifact_add", experiment_name="exp",
                                 run_name="ghost", artifact_name="log",
                                 path="/x")
        self.assertIn("❌", out)

    def test_list_artifacts(self):
        self._mk_run()
        mlflow.tool_mlflow(op="artifact_add", experiment_name="exp",
                           run_name="run-1", artifact_name="log",
                           path="/tmp/log.txt")
        out = mlflow.tool_mlflow(op="artifacts", experiment_name="exp",
                                 run_name="run-1")
        self.assertIn("ARTIFACTS", out)


class ModelTests(MlflowCase):
    def test_add_model(self):
        out = mlflow.tool_mlflow(op="model_add", name="mymodel",
                                 version="v1", stage="staging")
        self.assertIn("mymodel@v1", out)
        self.assertIn("add kiya", out.lower())

    def test_add_model_empty_version(self):
        out = mlflow.tool_mlflow(op="model_add", name="mymodel", version="")
        self.assertIn("❌", out)

    def test_add_model_bad_stage(self):
        out = mlflow.tool_mlflow(op="model_add", name="mymodel",
                                 version="v1", stage="bogus")
        self.assertIn("❌", out)

    def test_add_model_duplicate(self):
        mlflow.tool_mlflow(op="model_add", name="m", version="v1")
        out = mlflow.tool_mlflow(op="model_add", name="m", version="v1")
        self.assertIn("❌", out)

    def test_list_models(self):
        mlflow.tool_mlflow(op="model_add", name="list-model", version="v1")
        out = mlflow.tool_mlflow(op="models")
        self.assertIn("list-model", out)

    def test_show_model(self):
        mlflow.tool_mlflow(op="model_add", name="show-model", version="v1")
        out = mlflow.tool_mlflow(op="model_show", name="show-model@v1")
        self.assertIn("show-model", out)

    def test_show_missing_model(self):
        out = mlflow.tool_mlflow(op="model_show", name="ghost@v1")
        self.assertIn("❌", out)

    def test_transition_model(self):
        mlflow.tool_mlflow(op="model_add", name="m", version="v1")
        out = mlflow.tool_mlflow(op="model_transition", name="m@v1",
                                 stage="production")
        self.assertIn("production", out)

    def test_transition_bad_stage(self):
        mlflow.tool_mlflow(op="model_add", name="m", version="v1")
        out = mlflow.tool_mlflow(op="model_transition", name="m@v1",
                                 stage="bogus")
        self.assertIn("❌", out)

    def test_remove_model(self):
        mlflow.tool_mlflow(op="model_add", name="rm-model", version="v1")
        out = mlflow.tool_mlflow(op="model_remove", name="rm-model@v1")
        self.assertIn("removed", out)

    def test_remove_missing_model(self):
        out = mlflow.tool_mlflow(op="model_remove", name="ghost@v1")
        self.assertIn("❌", out)


class ServingTests(MlflowCase):
    def test_start_serving(self):
        mlflow.tool_mlflow(op="model_add", name="m", version="v1")
        out = mlflow.tool_mlflow(op="serve_start", name="m", version="v1",
                                 port=5001)
        self.assertIn("start", out.lower())
        self.assertIn("5001", out)

    def test_start_serving_missing_model(self):
        out = mlflow.tool_mlflow(op="serve_start", name="ghost",
                                 version="v1")
        self.assertIn("❌", out)

    def test_start_serving_bad_port(self):
        mlflow.tool_mlflow(op="model_add", name="m", version="v1")
        out = mlflow.tool_mlflow(op="serve_start", name="m", version="v1",
                                 port="bad")
        self.assertIn("❌", out)

    def test_list_serving(self):
        mlflow.tool_mlflow(op="model_add", name="m", version="v1")
        mlflow.tool_mlflow(op="serve_start", name="m", version="v1")
        out = mlflow.tool_mlflow(op="serving")
        self.assertIn("SERVING", out)

    def test_stop_serving(self):
        mlflow.tool_mlflow(op="model_add", name="m", version="v1")
        mlflow.tool_mlflow(op="serve_start", name="m", version="v1")
        out = mlflow.tool_mlflow(op="serve_stop", name="m@v1")
        self.assertIn("STOPPED", out)

    def test_show_serving(self):
        mlflow.tool_mlflow(op="model_add", name="m", version="v1")
        mlflow.tool_mlflow(op="serve_start", name="m", version="v1")
        out = mlflow.tool_mlflow(op="serve_status", name="m@v1")
        self.assertIn("RUNNING", out)

    def test_show_missing_serving(self):
        out = mlflow.tool_mlflow(op="serve_status", name="ghost@v1")
        self.assertIn("❌", out)


class ProjectTests(MlflowCase):
    def test_add_project(self):
        out = mlflow.tool_mlflow(op="project_add", name="proj",
                                 entry_point="train.py")
        self.assertIn("proj", out)
        self.assertIn("add kiya", out.lower())

    def test_add_project_bad_entry(self):
        out = mlflow.tool_mlflow(op="project_add", name="proj",
                                 entry_point="")
        self.assertIn("❌", out)

    def test_add_project_duplicate(self):
        mlflow.tool_mlflow(op="project_add", name="proj", entry_point="t.py")
        out = mlflow.tool_mlflow(op="project_add", name="proj",
                                 entry_point="t.py")
        self.assertIn("❌", out)

    def test_list_projects(self):
        mlflow.tool_mlflow(op="project_add", name="list-proj",
                           entry_point="t.py")
        out = mlflow.tool_mlflow(op="projects")
        self.assertIn("list-proj", out)

    def test_run_project(self):
        mlflow.tool_mlflow(op="project_add", name="proj", entry_point="t.py")
        out = mlflow.tool_mlflow(op="project_run", name="proj")
        self.assertIn("run #1", out)

    def test_run_missing_project(self):
        out = mlflow.tool_mlflow(op="project_run", name="ghost")
        self.assertIn("❌", out)


class StatsReportTests(MlflowCase):
    def test_stats(self):
        self._mk_run()
        out = mlflow.tool_mlflow(op="stats")
        self.assertIn("experiments", out.lower())

    def test_report(self):
        self._mk_exp()
        out = mlflow.tool_mlflow(op="report")
        self.assertIn("EXPERIMENTS", out.upper())

    def test_clean_dry(self):
        out = mlflow.tool_mlflow(op="clean")
        self.assertIn("DRY-RUN", out)

    def test_clean_confirm(self):
        self._mk_exp()
        out = mlflow.tool_mlflow(op="clean", confirm="yes")
        self.assertIn("experiments_dropped", out)


class DispatcherTests(MlflowCase):
    def test_non_prefix(self):
        self.assertIsNone(mlflow.handle_mlflow_command("wandb check"))
        self.assertIsNone(mlflow.handle_mlflow_command("optuna check"))

    def test_mlflow_route(self):
        self.assertIn("MLFLOW LAYER", mlflow.handle_mlflow_command("mlflow"))

    def test_experiments_route(self):
        self.assertIn("EXPERIMENTS", mlflow.handle_mlflow_command(
            "mlflow experiments"))

    def test_runs_route(self):
        mlflow.handle_mlflow_command("mlflow experiment add route-exp")
        mlflow.handle_mlflow_command("mlflow run add route-exp route-run")
        self.assertIn("route-run", mlflow.handle_mlflow_command(
            "mlflow runs route-exp"))

    def test_metrics_route(self):
        mlflow.handle_mlflow_command("mlflow experiment add m-exp")
        mlflow.handle_mlflow_command("mlflow run add m-exp m-run")
        mlflow.handle_mlflow_command(
            "mlflow metric log m-exp m-run acc 0.9")
        self.assertIn("METRICS", mlflow.handle_mlflow_command(
            "mlflow metric list m-exp m-run"))

    def test_params_route(self):
        mlflow.handle_mlflow_command("mlflow experiment add p-exp")
        mlflow.handle_mlflow_command(
            "mlflow run add p-exp p-run {\"lr\": 0.1}")
        self.assertIn("PARAM COMPARE", mlflow.handle_mlflow_command(
            "mlflow param compare p-exp"))

    def test_artifacts_route(self):
        mlflow.handle_mlflow_command("mlflow experiment add a-exp")
        mlflow.handle_mlflow_command("mlflow run add a-exp a-run")
        self.assertIn("add kiya", mlflow.handle_mlflow_command(
            "mlflow artifact add a-exp a-run log /tmp/log.txt").lower())

    def test_models_route(self):
        self.assertIn("MODELS", mlflow.handle_mlflow_command("mlflow models"))

    def test_serving_route(self):
        self.assertIn("SERVING", mlflow.handle_mlflow_command("mlflow serving"))

    def test_projects_route(self):
        self.assertIn("PROJECTS", mlflow.handle_mlflow_command(
            "mlflow projects"))

    def test_model_add_route(self):
        self.assertIn("add kiya", mlflow.handle_mlflow_command(
            "mlflow model add route-model v1").lower())

    def test_serve_start_route(self):
        mlflow.handle_mlflow_command("mlflow model add s-model v1")
        self.assertIn("start", mlflow.handle_mlflow_command(
            "mlflow serve start s-model v1 5002").lower())

    def test_project_add_route(self):
        self.assertIn("add kiya", mlflow.handle_mlflow_command(
            "mlflow project add route-proj train.py").lower())

    def test_stats_route(self):
        self.assertIn("experiments", mlflow.handle_mlflow_command(
            "mlflow stats"))

    def test_report_route(self):
        mlflow.handle_mlflow_command("mlflow experiment add r-exp")
        self.assertIn("EXPERIMENTS", mlflow.handle_mlflow_command(
            "mlflow report"))

    def test_clean_route(self):
        self.assertIn("DRY-RUN", mlflow.handle_mlflow_command("mlflow clean"))

    def test_unknown_sub(self):
        self.assertIn("mlflow ops", mlflow.handle_mlflow_command("mlflow bogus"))


class NeverRaisesTests(MlflowCase):
    def test_never_raises(self):
        for kw in ({"op": "run_show", "experiment_name": "ghost",
                    "run_name": "ghost"},
                   {"op": "metric_log", "experiment_name": "ghost",
                    "run_name": "ghost", "metric_name": "acc"},
                   {"op": "model_show", "name": "ghost@v1"},
                   {"op": "serve_status", "name": "ghost@v1"},
                   {"op": "project_run", "name": "ghost"}):
            out = mlflow.tool_mlflow(**kw)
            self.assertIn("❌", out)


if __name__ == "__main__":
    unittest.main()
