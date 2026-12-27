"""wandb layer tests (repo #29 / #44-nayi, Wave 41, MIT port).
Offline + deterministic: state/audit tmp mein, zero network.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import wandb_layer as wandb


class WandbCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        base = Path(self.tmp.name)
        self._saved = {k: os.environ.get(k) for k in (
            "OKTIMAS_WANDB_STATE",
            "OKTIMAS_WANDB_AUDIT_LOG")}
        os.environ["OKTIMAS_WANDB_STATE"] = str(base / "wandb_state.json")
        os.environ["OKTIMAS_WANDB_AUDIT_LOG"] = str(base / "wandb_audit.jsonl")

    def _restore(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


class ExperimentTests(WandbCase):
    def test_add_experiment(self):
        out = wandb.tool_wandb(op="experiment_add", name="my-exp",
                                project="my-project", description="Test exp")
        self.assertIn("my-exp", out)
        self.assertIn("add kiya", out.lower())

    def test_add_experiment_bad_name(self):
        out = wandb.tool_wandb(op="experiment_add", name="",
                                project="my-project")
        self.assertIn("❌", out)

    def test_add_experiment_bad_project(self):
        out = wandb.tool_wandb(op="experiment_add", name="my-exp",
                                project="")
        self.assertIn("❌", out)

    def test_list_experiments(self):
        wandb.tool_wandb(op="experiment_add", name="list-exp",
                          project="my-project")
        out = wandb.tool_wandb(op="experiments")
        self.assertIn("list-exp", out)

    def test_show_experiment(self):
        wandb.tool_wandb(op="experiment_add", name="show-exp",
                          project="my-project", description="desc")
        out = wandb.tool_wandb(op="experiment_show", name="show-exp")
        self.assertIn("show-exp", out)
        self.assertIn("my-project", out)

    def test_show_missing_experiment(self):
        out = wandb.tool_wandb(op="experiment_show", name="ghost-exp")
        self.assertIn("❌", out)

    def test_remove_experiment(self):
        wandb.tool_wandb(op="experiment_add", name="remove-exp",
                          project="my-project")
        out = wandb.tool_wandb(op="experiment_remove", name="remove-exp")
        self.assertIn("removed", out)

    def test_remove_missing_experiment(self):
        out = wandb.tool_wandb(op="experiment_remove", name="ghost-exp")
        self.assertIn("❌", out)


class RunTests(WandbCase):
    def test_add_run(self):
        wandb.tool_wandb(op="experiment_add", name="run-exp",
                          project="my-project")
        out = wandb.tool_wandb(op="run_add", name="run-exp",
                                run_name="run-1", config_json='{"lr": 0.01}')
        self.assertIn("run-1", out)
        self.assertIn("add kiya", out.lower())

    def test_add_run_bad_experiment(self):
        out = wandb.tool_wandb(op="run_add", name="ghost-exp",
                                run_name="run-1")
        self.assertIn("❌", out)

    def test_add_run_empty_run_name(self):
        wandb.tool_wandb(op="experiment_add", name="run-exp",
                          project="my-project")
        out = wandb.tool_wandb(op="run_add", name="run-exp",
                                run_name="")
        self.assertIn("❌", out)

    def test_add_run_bad_config_json(self):
        wandb.tool_wandb(op="experiment_add", name="run-exp",
                          project="my-project")
        out = wandb.tool_wandb(op="run_add", name="run-exp",
                                run_name="run-1", config_json="bad-json")
        self.assertIn("❌", out)

    def test_list_runs(self):
        wandb.tool_wandb(op="experiment_add", name="list-exp",
                          project="my-project")
        wandb.tool_wandb(op="run_add", name="list-exp",
                          run_name="run-1")
        out = wandb.tool_wandb(op="runs", name="list-exp")
        self.assertIn("run-1", out)

    def test_list_runs_missing_experiment(self):
        out = wandb.tool_wandb(op="runs", name="ghost-exp")
        self.assertIn("❌", out)

    def test_show_run(self):
        wandb.tool_wandb(op="experiment_add", name="show-exp",
                          project="my-project")
        wandb.tool_wandb(op="run_add", name="show-exp",
                          run_name="show-run")
        out = wandb.tool_wandb(op="run_show", name="show-exp",
                                run_name="show-run")
        self.assertIn("show-run", out)

    def test_show_missing_run(self):
        wandb.tool_wandb(op="experiment_add", name="show-exp",
                          project="my-project")
        out = wandb.tool_wandb(op="run_show", name="show-exp",
                                run_name="ghost-run")
        self.assertIn("❌", out)

    def test_stop_run(self):
        wandb.tool_wandb(op="experiment_add", name="stop-exp",
                          project="my-project")
        wandb.tool_wandb(op="run_add", name="stop-exp",
                          run_name="stop-run")
        out = wandb.tool_wandb(op="run_stop", name="stop-exp",
                                run_name="stop-run")
        self.assertIn("stopped", out)

    def test_stop_missing_run(self):
        wandb.tool_wandb(op="experiment_add", name="stop-exp",
                          project="my-project")
        out = wandb.tool_wandb(op="run_stop", name="stop-exp",
                                run_name="ghost-run")
        self.assertIn("❌", out)


class MetricTests(WandbCase):
    def test_log_metric(self):
        wandb.tool_wandb(op="experiment_add", name="metric-exp",
                          project="my-project")
        wandb.tool_wandb(op="run_add", name="metric-exp",
                          run_name="metric-run")
        out = wandb.tool_wandb(op="metric_log", name="metric-exp",
                                run_name="metric-run",
                                metric_name="accuracy", value=0.95)
        self.assertIn("log kiya", out.lower())

    def test_log_metric_bad_value(self):
        wandb.tool_wandb(op="experiment_add", name="metric-exp",
                          project="my-project")
        wandb.tool_wandb(op="run_add", name="metric-exp",
                          run_name="metric-run")
        out = wandb.tool_wandb(op="metric_log", name="metric-exp",
                                run_name="metric-run",
                                metric_name="acc", value="bad")
        self.assertIn("❌", out)

    def test_log_metrics_list(self):
        wandb.tool_wandb(op="experiment_add", name="list-exp",
                          project="my-project")
        wandb.tool_wandb(op="run_add", name="list-exp",
                          run_name="metric-run")
        wandb.tool_wandb(op="metric_log", name="list-exp",
                          run_name="metric-run", metric_name="acc", value=0.9)
        out = wandb.tool_wandb(op="metric_list", name="list-exp",
                                run_name="metric-run")
        self.assertIn("METRICS", out)


class ArtifactTests(WandbCase):
    def test_add_artifact(self):
        out = wandb.tool_wandb(op="artifact_add", name="my-artifact",
                                artifact_type="model",
                                path="/models/model.pt", version="v1")
        self.assertIn("my-artifact", out)
        self.assertIn("add kiya", out.lower())

    def test_add_artifact_bad_type(self):
        out = wandb.tool_wandb(op="artifact_add", name="my-artifact",
                                artifact_type="bad_type",
                                path="/models/model.pt")
        self.assertIn("❌", out)

    def test_add_artifact_empty_path(self):
        out = wandb.tool_wandb(op="artifact_add", name="my-artifact",
                                artifact_type="model", path="")
        self.assertIn("❌", out)

    def test_list_artifacts(self):
        wandb.tool_wandb(op="artifact_add", name="list-art",
                          artifact_type="dataset",
                          path="/data/data.csv")
        out = wandb.tool_wandb(op="artifacts")
        self.assertIn("list-art", out)

    def test_show_artifact(self):
        wandb.tool_wandb(op="artifact_add", name="show-art",
                          artifact_type="model",
                          path="/models/model.pt")
        out = wandb.tool_wandb(op="artifact_show", name="show-art")
        self.assertIn("show-art", out)
        self.assertIn("model", out)

    def test_show_missing_artifact(self):
        out = wandb.tool_wandb(op="artifact_show", name="ghost-art")
        self.assertIn("❌", out)

    def test_remove_artifact(self):
        wandb.tool_wandb(op="artifact_add", name="remove-art",
                          artifact_type="model",
                          path="/models/model.pt")
        out = wandb.tool_wandb(op="artifact_remove", name="remove-art")
        self.assertIn("removed", out)

    def test_remove_missing_artifact(self):
        out = wandb.tool_wandb(op="artifact_remove", name="ghost-art")
        self.assertIn("❌", out)


class SweepTests(WandbCase):
    def test_add_sweep(self):
        out = wandb.tool_wandb(op="sweep_add", name="my-sweep",
                                sweep_config_json='{"method": "random"}',
                                max_runs=10)
        self.assertIn("my-sweep", out)
        self.assertIn("add kiya", out.lower())

    def test_add_sweep_bad_config(self):
        out = wandb.tool_wandb(op="sweep_add", name="my-sweep",
                                sweep_config_json="bad-json")
        self.assertIn("❌", out)

    def test_list_sweeps(self):
        wandb.tool_wandb(op="sweep_add", name="list-sweep",
                          sweep_config_json='{}')
        out = wandb.tool_wandb(op="sweeps")
        self.assertIn("list-sweep", out)

    def test_show_sweep(self):
        wandb.tool_wandb(op="sweep_add", name="show-sweep",
                          sweep_config_json='{}')
        out = wandb.tool_wandb(op="sweep_show", name="show-sweep")
        self.assertIn("show-sweep", out)

    def test_show_missing_sweep(self):
        out = wandb.tool_wandb(op="sweep_show", name="ghost-sweep")
        self.assertIn("❌", out)

    def test_remove_sweep(self):
        wandb.tool_wandb(op="sweep_add", name="remove-sweep",
                          sweep_config_json='{}')
        out = wandb.tool_wandb(op="sweep_remove", name="remove-sweep")
        self.assertIn("removed", out)

    def test_remove_missing_sweep(self):
        out = wandb.tool_wandb(op="sweep_remove", name="ghost-sweep")
        self.assertIn("❌", out)


class ModelTests(WandbCase):
    def test_add_model(self):
        out = wandb.tool_wandb(op="model_add", name="my-model",
                                version="v1",
                                path="/models/model.pt")
        self.assertIn("my-model", out)
        self.assertIn("add kiya", out.lower())

    def test_add_model_empty_name(self):
        out = wandb.tool_wandb(op="model_add", name="",
                                version="v1",
                                path="/models/model.pt")
        self.assertIn("❌", out)

    def test_add_model_empty_version(self):
        out = wandb.tool_wandb(op="model_add", name="my-model",
                                version="",
                                path="/models/model.pt")
        self.assertIn("❌", out)

    def test_list_models(self):
        wandb.tool_wandb(op="model_add", name="list-model",
                          version="v1",
                          path="/models/model.pt")
        out = wandb.tool_wandb(op="models")
        self.assertIn("list-model", out)

    def test_show_model(self):
        wandb.tool_wandb(op="model_add", name="show-model",
                          version="v1",
                          path="/models/model.pt")
        out = wandb.tool_wandb(op="model_show", name="show-model")
        self.assertIn("show-model", out)

    def test_show_missing_model(self):
        out = wandb.tool_wandb(op="model_show", name="ghost-model")
        self.assertIn("❌", out)

    def test_remove_model(self):
        wandb.tool_wandb(op="model_add", name="remove-model",
                          version="v1",
                          path="/models/model.pt")
        out = wandb.tool_wandb(op="model_remove", name="remove-model")
        self.assertIn("removed", out)

    def test_remove_missing_model(self):
        out = wandb.tool_wandb(op="model_remove", name="ghost-model")
        self.assertIn("❌", out)


class StatsReportTests(WandbCase):
    def test_stats(self):
        wandb.tool_wandb(op="experiment_add", name="stats-exp",
                          project="my-project")
        wandb.tool_wandb(op="run_add", name="stats-exp",
                          run_name="stats-run")
        out = wandb.tool_wandb(op="stats")
        self.assertIn("experiments", out.lower())

    def test_report(self):
        wandb.tool_wandb(op="experiment_add", name="report-exp",
                          project="my-project")
        wandb.tool_wandb(op="run_add", name="report-exp",
                          run_name="report-run")
        wandb.tool_wandb(op="metric_log", name="report-exp",
                          run_name="report-run",
                          metric_name="accuracy", value=0.95)
        out = wandb.tool_wandb(op="report")
        self.assertIn("EXPERIMENTS", out.upper())

    def test_clean_dry(self):
        out = wandb.tool_wandb(op="clean")
        self.assertIn("DRY-RUN", out)

    def test_clean_confirm(self):
        wandb.tool_wandb(op="experiment_add", name="clean-exp",
                          project="my-project")
        out = wandb.tool_wandb(op="clean", confirm="yes")
        self.assertIn("experiments_dropped", out)


class DispatcherTests(WandbCase):
    def test_non_prefix(self):
        self.assertIsNone(wandb.handle_wandb_command("shap check"))
        self.assertIsNone(wandb.handle_wandb_command("optuna check"))

    def test_wandb_route(self):
        self.assertIn("WANDB LAYER", wandb.handle_wandb_command("wandb"))

    def test_experiments_route(self):
        self.assertIn("EXPERIMENTS", wandb.handle_wandb_command("wandb experiments"))

    def test_runs_route(self):
        wandb.handle_wandb_command("wandb experiment add route-exp my-project")
        wandb.handle_wandb_command("wandb run add route-exp route-run")
        self.assertIn("route-run", wandb.handle_wandb_command("wandb runs route-exp"))

    def test_artifacts_route(self):
        self.assertIn("ARTIFACTS", wandb.handle_wandb_command("wandb artifacts"))

    def test_models_route(self):
        self.assertIn("MODELS", wandb.handle_wandb_command("wandb models"))

    def test_sweeps_route(self):
        self.assertIn("SWEEPS", wandb.handle_wandb_command("wandb sweeps"))

    def test_experiment_add_route(self):
        wandb.handle_wandb_command("wandb experiment add route-exp my-project")
        self.assertIn("add kiya", wandb.handle_wandb_command(
            "wandb experiment add route-exp-2 my-project").lower())

    def test_run_add_route(self):
        wandb.handle_wandb_command("wandb experiment add route-run my-project")
        self.assertIn("add kiya", wandb.handle_wandb_command(
            "wandb run add route-run route-run").lower())

    def test_metric_log_route(self):
        wandb.handle_wandb_command("wandb experiment add route-metric my-project")
        wandb.handle_wandb_command("wandb run add route-metric route-run")
        self.assertIn("log kiya", wandb.handle_wandb_command(
            "wandb metric log route-metric route-run accuracy 0.95").lower())

    def test_artifact_add_route(self):
        self.assertIn("add kiya", wandb.handle_wandb_command(
            "wandb artifact add route-art model /models/model.pt").lower())

    def test_sweep_add_route(self):
        self.assertIn("add kiya", wandb.handle_wandb_command(
            "wandb sweep add route-sweep {}").lower())

    def test_model_add_route(self):
        self.assertIn("add kiya", wandb.handle_wandb_command(
            "wandb model add route-model v1 /models/model.pt").lower())

    def test_stats_route(self):
        self.assertIn("experiments", wandb.handle_wandb_command("wandb stats"))

    def test_report_route(self):
        wandb.handle_wandb_command("wandb experiment add route-report my-project")
        self.assertIn("EXPERIMENTS", wandb.handle_wandb_command("wandb report"))

    def test_clean_route(self):
        self.assertIn("DRY-RUN", wandb.handle_wandb_command("wandb clean"))

    def test_unknown_sub(self):
        self.assertIn("wandb ops", wandb.handle_wandb_command("wandb bogus"))


class NeverRaisesTests(WandbCase):
    def test_never_raises(self):
        for kw in ({"op": "run_show", "name": "ghost", "run_name": "ghost"},
                   {"op": "metric_log", "name": "ghost",
                    "run_name": "ghost", "metric_name": "acc"},
                   {"op": "artifact_show", "name": "ghost"}):
            out = wandb.tool_wandb(**kw)
            self.assertIn("❌", out)


if __name__ == "__main__":
    unittest.main()
