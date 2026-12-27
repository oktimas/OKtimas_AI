"""dvc layer tests (repo #32 / #45-nayi, Wave 43, Apache-2.0 port).
Offline + deterministic: state/audit tmp mein, zero network.
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import dvc_layer as dvc


class DvcCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        base = Path(self.tmp.name)
        self._saved = {k: os.environ.get(k) for k in (
            "OKTIMAS_DVC_STATE",
            "OKTIMAS_DVC_AUDIT_LOG")}
        os.environ["OKTIMAS_DVC_STATE"] = str(base / "dvc_state.json")
        os.environ["OKTIMAS_DVC_AUDIT_LOG"] = str(base / "dvc_audit.jsonl")

    def _restore(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def _mk_exp(self, name="exp"):
        dvc.handle_dvc_command(f"dvc experiment add {name}")

    def _mk_run(self, exp="exp", run="run-1"):
        dvc.handle_dvc_command(f"dvc experiment add {exp}")
        dvc.handle_dvc_command(f"dvc run add {exp} {run}")


class RunTests(DvcCase):
    def test_add_run(self):
        self._mk_exp()
        out = dvc.handle_dvc_command("dvc run add exp run-1")
        self.assertIn("run-1", str(out))
        self.assertIn("add kiya", out.get("message", "").lower())

    def test_add_run_bad_experiment(self):
        out = dvc.handle_dvc_command("dvc run add ghost run-1")
        self.assertIn("❌", out)

    def test_add_run_empty_run_name(self):
        self._mk_exp()
        out = dvc.handle_dvc_command("dvc run add exp ")
        self.assertIn("❌", out)

    def test_list_runs(self):
        self._mk_run()
        out = dvc.handle_dvc_command("dvc runs exp")
        self.assertIn("run-1", str(out))

    def test_list_runs_missing_experiment(self):
        out = dvc.handle_dvc_command("dvc runs ghost")
        self.assertIn("❌", out)

    def test_show_run(self):
        self._mk_run()
        out = dvc.handle_dvc_command("dvc run show exp run-1")
        self.assertIn("run-1", str(out))

    def test_show_missing_run(self):
        self._mk_exp()
        out = dvc.handle_dvc_command("dvc run show exp ghost")
        self.assertIn("❌", out)

    def test_stop_run(self):
        self._mk_run()
        out = dvc.handle_dvc_command("dvc run stop exp run-1")
        self.assertIn("FINISHED", str(out))

    def test_stop_missing_run(self):
        self._mk_exp()
        out = dvc.handle_dvc_command("dvc run stop exp ghost")
        self.assertIn("❌", out)


class MetricTests(DvcCase):
    def test_log_metric(self):
        self._mk_run()
        out = dvc.handle_dvc_command("dvc metric log exp run-1 acc 0.95 10")
        self.assertIn("log kiya", out.get("message", "").lower())

    def test_log_metric_bad_value(self):
        self._mk_run()
        out = dvc.handle_dvc_command("dvc metric log exp run-1 acc bad")
        self.assertIn("❌", out)

    def test_log_metric_missing_run(self):
        self._mk_exp()
        out = dvc.handle_dvc_command("dvc metric log exp ghost acc 1.0")
        self.assertIn("❌", out)

    def test_list_metrics(self):
        self._mk_run()
        dvc.handle_dvc_command("dvc metric log exp run-1 acc 0.9")
        out = dvc.handle_dvc_command("dvc metric list exp run-1")
        self.assertIn("METRICS", str(out))


class ArtifactTests(DvcCase):
    def test_add_artifact(self):
        self._mk_run()
        out = dvc.handle_dvc_command("dvc artifact add exp run-1 log /tmp/log.txt")
        self.assertIn("log", str(out))
        self.assertIn("add kiya", out.get("message", "").lower())

    def test_add_artifact_bad_path(self):
        self._mk_run()
        out = dvc.handle_dvc_command("dvc artifact add exp run-1 log ")
        self.assertIn("❌", out)

    def test_add_artifact_missing_run(self):
        self._mk_exp()
        out = dvc.handle_dvc_command("dvc artifact add exp ghost log /x")
        self.assertIn("❌", out)

    def test_list_artifacts(self):
        self._mk_run()
        dvc.handle_dvc_command("dvc artifact add exp run-1 log /tmp/log.txt")
        out = dvc.handle_dvc_command("dvc artifact list exp run-1")
        self.assertIn("ARTIFACTS", str(out))


class StageTests(DvcCase):
    def test_add_stage(self):
        out = dvc.handle_dvc_command("dvc stage add my-stage")
        self.assertIn("my-stage", str(out))
        self.assertIn("add kiya", out.get("message", "").lower())

    def test_add_stage_bad_name(self):
        out = dvc.handle_dvc_command("dvc stage add ")
        self.assertIn("❌", out)

    def test_list_stages(self):
        dvc.handle_dvc_command("dvc stage add stage-1")
        out = dvc.handle_dvc_command("dvc stage")
        self.assertIn("STAGES", str(out))

    def test_show_stage(self):
        dvc.handle_dvc_command("dvc stage add show-stage")
        out = dvc.handle_dvc_command("dvc stage show show-stage")
        self.assertIn("show-stage", str(out))

    def test_transition_stage(self):
        dvc.handle_dvc_command("dvc stage add m")
        out = dvc.handle_dvc_command("dvc stage transition m stage production")
        self.assertIn("production", str(out))

    def test_transition_bad_stage(self):
        dvc.handle_dvc_command("dvc stage add m")
        out = dvc.handle_dvc_command("dvc stage transition m stage bogus")
        self.assertIn("❌", out)


class CompareTests(DvcCase):
    def test_compare_params(self):
        self._mk_exp()
        # Create runs with params
        dvc.handle_dvc_command("dvc run add exp a")
        dvc.handle_dvc_command("dvc run add exp b")
        out = dvc.handle_dvc_command("dvc param compare a")
        self.assertIn("PARAMS DIFF", str(out))

    def test_compare_metrics(self):
        self._mk_run()
        dvc.handle_dvc_command("dvc metric log exp run-1 acc 0.9")
        out = dvc.handle_dvc_command("dvc metric compare run-1")
        self.assertIn("METRICS DIFF", str(out))


class ViewTests(DvcCase):
    def test_check(self):
        out = dvc.handle_dvc_command("dvc check")
        self.assertIn("DVC LAYER", str(out))

    def test_version(self):
        out = dvc.handle_dvc_command("dvc version")
        self.assertIn("DVC LAYER v", str(out))

    def test_stats(self):
        self._mk_run()
        out = dvc.handle_dvc_command("dvc stats")
        self.assertIn("experiments", str(out).lower())

    def test_report(self):
        self._mk_exp()
        out = dvc.handle_dvc_command("dvc report")
        self.assertIn("EXPERIMENTS", str(out).upper())

    def test_clean_dry(self):
        out = dvc.handle_dvc_command("dvc clean")
        self.assertIn("DRY-RUN", str(out))

    def test_clean_confirm(self):
        self._mk_exp()
        out = dvc.handle_dvc_command("dvc clean confirm=yes")
        self.assertIn("experiments_dropped", out)


class DispatcherTests(DvcCase):
    def test_non_prefix(self):
        self.assertIsNone(dvc.handle_dvc_command("wandb check"))
        self.assertIsNone(dvc.handle_dvc_command("optuna check"))

    def test_dvc_route(self):
        self.assertIn("DVC LAYER", dvc.handle_dvc_command("dvc"))

    def test_experiments_route(self):
        self.assertIn("EXPERIMENTS", dvc.handle_dvc_command("dvc experiments"))

    def test_runs_route(self):
        dvc.handle_dvc_command("dvc experiment add route-exp")
        dvc.handle_dvc_command("dvc run add route-exp route-run")
        self.assertIn("route-run", dvc.handle_dvc_command("dvc runs route-exp"))

    def test_metrics_route(self):
        dvc.handle_dvc_command("dvc experiment add m-exp")
        dvc.handle_dvc_command("dvc run add m-exp m-run")
        dvc.handle_dvc_command("dvc metric log m-exp m-run acc 0.9")
        self.assertIn("METRICS", dvc.handle_dvc_command(
            "dvc metric list m-exp m-run"))

    def test_params_route(self):
        dvc.handle_dvc_command("dvc experiment add p-exp")
        dvc.handle_dvc_command("dvc run add p-exp p-run")
        self.assertIn("PARAMS DIFF", dvc.handle_dvc_command(
            "dvc param compare p-run"))

    def test_artifacts_route(self):
        dvc.handle_dvc_command("dvc experiment add a-exp")
        dvc.handle_dvc_command("dvc run add a-exp a-run")
        out = dvc.handle_dvc_command("dvc artifact add a-exp a-run log /tmp/log.txt")
        self.assertIn("add kiya", out.get("message", "").lower())

    def test_stage_route(self):
        self.assertIn("STAGES", dvc.handle_dvc_command("dvc stage"))

    def test_model_route(self):
        self.assertIn("STAGES", dvc.handle_dvc_command("dvc stage"))

    def test_reproduce_route(self):
        dvc.handle_dvc_command("dvc experiment add r-exp")
        dvc.handle_dvc_command("dvc run add r-exp r-run")
        out = dvc.handle_dvc_command("dvc reproduce r-run")
        self.assertIn("reproduced", str(out).lower())

    def test_stats_route(self):
        self.assertIn("experiments", dvc.handle_dvc_command("dvc stats"))

    def test_report_route(self):
        dvc.handle_dvc_command("dvc experiment add r-exp")
        out = dvc.handle_dvc_command("dvc report")
        self.assertIn("EXPERIMENTS", str(out).upper())

    def test_clean_route(self):
        self.assertIn("DRY-RUN", dvc.handle_dvc_command("dvc clean"))

    def test_unknown_sub(self):
        self.assertIn("dvc ops", dvc.handle_dvc_command("dvc bogus"))


class NeverRaisesTests(DvcCase):
    def test_never_raises(self):
        for kw in (
            {'op': 'run_show', 'experiment_name': 'ghost',
             'run_name': 'ghost'},
            {'op': 'metric_log', 'experiment_name': 'ghost',
             'run_name': 'ghost', 'metric_name': 'acc'},
            {'op': 'stage_show', 'name': 'ghost@v1'},
            {'op': 'artifact_add', 'experiment_name': 'exp',
             'run_name': 'ghost', 'artifact_name': 'log',
             'path': '/x'},
            {'op': 'clean'}):
            out = dvc.tool_dvc(**kw)
            # clean without confirm=yes returns ⚠️ DRY-RUN, others return ❌
            if kw['op'] == 'clean':
                self.assertIn("⚠️", out)
            else:
                self.assertIn("❌", out)


if __name__ == "__main__":
    unittest.main()