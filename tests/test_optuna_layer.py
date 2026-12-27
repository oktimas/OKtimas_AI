"""Optuna layer tests (repo #26 / #41-nayi, Wave 38, MIT port).
Offline + deterministic: state/audit tmp mein, zero network.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import optuna_layer as optuna


class OptunaCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        base = Path(self.tmp.name)
        self._saved = {k: os.environ.get(k) for k in (
            "OKTIMAS_OPTUNA_STATE",
            "OKTIMAS_OPTUNA_AUDIT_LOG")}
        os.environ["OKTIMAS_OPTUNA_STATE"] = str(base / "optuna_state.json")
        os.environ["OKTIMAS_OPTUNA_AUDIT_LOG"] = str(base / "optuna_audit.jsonl")

    def _restore(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


class StudyTests(OptunaCase):
    def test_add_study(self):
        out = optuna.tool_optuna(op="study_add", study_name="my-study",
                                  direction="minimize", sampler="tpe", pruner="median")
        self.assertIn("my-study", out)
        self.assertIn("add kiya", out.lower())

    def test_add_study_bad_direction(self):
        out = optuna.tool_optuna(op="study_add", study_name="bad-study",
                                  direction="bad_dir")
        self.assertIn("❌", out)

    def test_add_study_bad_sampler(self):
        out = optuna.tool_optuna(op="study_add", study_name="bad-study",
                                  direction="minimize", sampler="bad_sampler")
        self.assertIn("❌", out)

    def test_add_study_bad_pruner(self):
        out = optuna.tool_optuna(op="study_add", study_name="bad-study",
                                  direction="minimize", sampler="tpe", pruner="bad_pruner")
        self.assertIn("❌", out)

    def test_add_study_empty_name(self):
        out = optuna.tool_optuna(op="study_add", study_name="",
                                  direction="minimize")
        self.assertIn("❌", out)

    def test_list_studies(self):
        optuna.tool_optuna(op="study_add", study_name="list-study",
                            direction="maximize")
        out = optuna.tool_optuna(op="studies")
        self.assertIn("list-study", out)

    def test_show_study(self):
        optuna.tool_optuna(op="study_add", study_name="show-study",
                            direction="minimize", sampler="cma_es", pruner="hyperband")
        out = optuna.tool_optuna(op="study_show", study_name="show-study")
        self.assertIn("show-study", out)
        self.assertIn("cma_es", out)

    def test_show_missing_study(self):
        out = optuna.tool_optuna(op="study_show", study_name="ghost-study")
        self.assertIn("❌", out)

    def test_remove_study(self):
        optuna.tool_optuna(op="study_add", study_name="remove-study",
                            direction="minimize")
        out = optuna.tool_optuna(op="study_remove", study_name="remove-study")
        self.assertIn("removed", out)

    def test_remove_missing_study(self):
        out = optuna.tool_optuna(op="study_remove", study_name="ghost-study")
        self.assertIn("❌", out)


class TrialTests(OptunaCase):
    def test_add_trial(self):
        optuna.tool_optuna(op="study_add", study_name="trial-study",
                            direction="minimize")
        out = optuna.tool_optuna(op="trial_add", study_name="trial-study",
                                  params_json='{"lr": 0.01, "batch": 32}',
                                  value=0.5, status="COMPLETE")
        self.assertIn("trial-study", out)
        self.assertIn("0.5", out)

    def test_add_trial_missing_study(self):
        out = optuna.tool_optuna(op="trial_add", study_name="ghost-study",
                                  params_json='{}', value=0.5)
        self.assertIn("❌", out)

    def test_add_trial_bad_params_json(self):
        optuna.tool_optuna(op="study_add", study_name="trial-study",
                            direction="minimize")
        out = optuna.tool_optuna(op="trial_add", study_name="trial-study",
                                  params_json='not-json', value=0.5)
        self.assertIn("❌", out)

    def test_add_trial_bad_value(self):
        optuna.tool_optuna(op="study_add", study_name="trial-study",
                            direction="minimize")
        out = optuna.tool_optuna(op="trial_add", study_name="trial-study",
                                  params_json='{}', value="not-a-number")
        self.assertIn("❌", out)

    def test_list_trials(self):
        optuna.tool_optuna(op="study_add", study_name="tlist-study",
                            direction="minimize")
        optuna.tool_optuna(op="trial_add", study_name="tlist-study",
                            params_json='{"x": 1}', value=0.3)
        out = optuna.tool_optuna(op="trials", study_name="tlist-study")
        self.assertIn("TRIALS", out)

    def test_list_trials_missing_study(self):
        out = optuna.tool_optuna(op="trials", study_name="ghost-study")
        self.assertIn("❌", out)

    def test_show_trial(self):
        optuna.tool_optuna(op="study_add", study_name="tshow-study",
                            direction="minimize")
        optuna.tool_optuna(op="trial_add", study_name="tshow-study",
                            params_json='{"x": 1}', value=0.3)
        out = optuna.tool_optuna(op="trial_show", study_name="tshow-study",
                                  trial_id="trial_1")
        self.assertIn("trial_1", out)

    def test_show_missing_trial(self):
        optuna.tool_optuna(op="study_add", study_name="tshow-study",
                            direction="minimize")
        out = optuna.tool_optuna(op="trial_show", study_name="tshow-study",
                                  trial_id="trial_999")
        self.assertIn("❌", out)

    def test_remove_trial(self):
        optuna.tool_optuna(op="study_add", study_name="trem-study",
                            direction="minimize")
        optuna.tool_optuna(op="trial_add", study_name="trem-study",
                            params_json='{"x": 1}', value=0.3)
        out = optuna.tool_optuna(op="trial_remove", study_name="trem-study",
                                  trial_id="trial_1")
        self.assertIn("removed", out)

    def test_best_trial(self):
        optuna.tool_optuna(op="study_add", study_name="best-study",
                            direction="minimize")
        optuna.tool_optuna(op="trial_add", study_name="best-study",
                            params_json='{"lr": 0.01}', value=0.5)
        optuna.tool_optuna(op="trial_add", study_name="best-study",
                            params_json='{"lr": 0.001}', value=0.3)
        out = optuna.tool_optuna(op="best", study_name="best-study")
        self.assertIn("BEST", out)
        self.assertIn("0.3", out)

    def test_best_trial_no_trials(self):
        optuna.tool_optuna(op="study_add", study_name="empty-study",
                            direction="minimize")
        out = optuna.tool_optuna(op="best", study_name="empty-study")
        self.assertIn("koi trial nahi", out)

    def test_best_missing_study(self):
        out = optuna.tool_optuna(op="best", study_name="ghost-study")
        self.assertIn("❌", out)


class StatsReportTests(OptunaCase):
    def test_stats(self):
        optuna.tool_optuna(op="study_add", study_name="stats-study",
                            direction="minimize")
        optuna.tool_optuna(op="trial_add", study_name="stats-study",
                            params_json='{}', value=0.5)
        out = optuna.tool_optuna(op="stats")
        self.assertIn("studies", out.lower())

    def test_report(self):
        optuna.tool_optuna(op="study_add", study_name="report-study",
                            direction="minimize")
        out = optuna.tool_optuna(op="report")
        self.assertIn("studies", out.lower())

    def test_clean_dry(self):
        out = optuna.tool_optuna(op="clean")
        self.assertIn("DRY-RUN", out)

    def test_clean_confirm(self):
        optuna.tool_optuna(op="study_add", study_name="clean-study",
                            direction="minimize")
        out = optuna.tool_optuna(op="clean", confirm="yes")
        self.assertIn("studies_dropped", out)


class DispatcherTests(OptunaCase):
    def test_non_prefix(self):
        self.assertIsNone(optuna.handle_optuna_command("ray check"))
        self.assertIsNone(optuna.handle_optuna_command("vllm check"))

    def test_optuna_route(self):
        self.assertIn("OPTUNA LAYER", optuna.handle_optuna_command("optuna"))

    def test_studies_route(self):
        self.assertIn("STUDIES", optuna.handle_optuna_command("optuna studies"))

    def test_study_add_route(self):
        self.assertIn("add kiya", optuna.handle_optuna_command(
            "optuna study add route-study minimize tpe median").lower())

    def test_trial_add_route(self):
        optuna.handle_optuna_command("optuna study add route-trial minimize")
        self.assertIn("add kiya", optuna.handle_optuna_command(
            'optuna trial add route-trial {"x":1} 0.5'.lower()))

    def test_trials_route(self):
        optuna.handle_optuna_command("optuna study add route-trials minimize")
        self.assertIn("TRIALS", optuna.handle_optuna_command(
            "optuna trials route-trials"))

    def test_best_route(self):
        optuna.handle_optuna_command("optuna study add route-best minimize")
        optuna.handle_optuna_command('optuna trial add route-best {"x":1} 0.5')
        self.assertIn("BEST", optuna.handle_optuna_command("optuna best route-best"))

    def test_stats_route(self):
        self.assertIn("studies", optuna.handle_optuna_command("optuna stats"))

    def test_report_route(self):
        self.assertIn("studies", optuna.handle_optuna_command("optuna report"))

    def test_clean_route(self):
        self.assertIn("DRY-RUN", optuna.handle_optuna_command("optuna clean"))

    def test_unknown_sub(self):
        self.assertIn("optuna ops", optuna.handle_optuna_command("optuna bogus"))


class NeverRaisesTests(OptunaCase):
    def test_never_raises(self):
        for kw in ({"op": "study_show", "study_name": "ghost"},
                   {"op": "trial_show", "study_name": "ghost", "trial_id": "trial_1"},
                   {"op": "best", "study_name": "ghost"}):
            out = optuna.tool_optuna(**kw)
            self.assertIn("❌", out)


if __name__ == "__main__":
    unittest.main()
