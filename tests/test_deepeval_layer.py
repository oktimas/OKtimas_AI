"""deepeval layer tests (repo #28 / #43-nayi, Wave 40, Apache-2.0 port).
Offline + deterministic: state/audit tmp mein, zero network.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import deepeval_layer as deepeval


class DeepevalCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        base = Path(self.tmp.name)
        self._saved = {k: os.environ.get(k) for k in (
            "OKTIMAS_DEEPEVAL_STATE",
            "OKTIMAS_DEEPEVAL_AUDIT_LOG")}
        os.environ["OKTIMAS_DEEPEVAL_STATE"] = str(base / "deepeval_state.json")
        os.environ["OKTIMAS_DEEPEVAL_AUDIT_LOG"] = str(base / "deepeval_audit.jsonl")

    def _restore(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


class MetricTests(DeepevalCase):
    def test_add_metric(self):
        out = deepeval.tool_deepeval(op="metric_add", name="answer-relevancy",
                                      metric_type="answer_relevancy", threshold=0.7)
        self.assertIn("answer-relevancy", out)
        self.assertIn("add kiya", out.lower())

    def test_add_metric_bad_type(self):
        out = deepeval.tool_deepeval(op="metric_add", name="bad-metric",
                                      metric_type="bad_type")
        self.assertIn("❌", out)

    def test_add_metric_empty_name(self):
        out = deepeval.tool_deepeval(op="metric_add", name="",
                                      metric_type="answer_relevancy")
        self.assertIn("❌", out)

    def test_add_metric_bad_threshold(self):
        out = deepeval.tool_deepeval(op="metric_add", name="bad-thresh",
                                      metric_type="answer_relevancy", threshold="bad")
        self.assertIn("❌", out)

    def test_list_metrics(self):
        deepeval.tool_deepeval(op="metric_add", name="list-metric",
                                metric_type="faithfulness")
        out = deepeval.tool_deepeval(op="metrics")
        self.assertIn("list-metric", out)

    def test_show_metric(self):
        deepeval.tool_deepeval(op="metric_add", name="show-metric",
                                metric_type="hallucination", threshold=0.8)
        out = deepeval.tool_deepeval(op="metric_show", name="show-metric")
        self.assertIn("show-metric", out)
        self.assertIn("hallucination", out)

    def test_show_missing_metric(self):
        out = deepeval.tool_deepeval(op="metric_show", name="ghost-metric")
        self.assertIn("❌", out)

    def test_remove_metric(self):
        deepeval.tool_deepeval(op="metric_add", name="remove-metric",
                                metric_type="toxicity")
        out = deepeval.tool_deepeval(op="metric_remove", name="remove-metric")
        self.assertIn("removed", out)

    def test_remove_missing_metric(self):
        out = deepeval.tool_deepeval(op="metric_remove", name="ghost-metric")
        self.assertIn("❌", out)


class TestCaseTests(DeepevalCase):
    def test_add_testcase(self):
        out = deepeval.tool_deepeval(op="testcase_add", name="tc-1",
                                      input_text="What is 2+2?",
                                      output_text="4", expected="4")
        self.assertIn("tc-1", out)
        self.assertIn("add kiya", out.lower())

    def test_add_testcase_empty_input(self):
        out = deepeval.tool_deepeval(op="testcase_add", name="tc-2",
                                      input_text="")
        self.assertIn("❌", out)

    def test_add_testcase_empty_name(self):
        out = deepeval.tool_deepeval(op="testcase_add", name="",
                                      input_text="hello")
        self.assertIn("❌", out)

    def test_list_testcases(self):
        deepeval.tool_deepeval(op="testcase_add", name="list-tc",
                                input_text="hi", output_text="hello")
        out = deepeval.tool_deepeval(op="testcases")
        self.assertIn("list-tc", out)

    def test_show_testcase(self):
        deepeval.tool_deepeval(op="testcase_add", name="show-tc",
                                input_text="hi", output_text="hello")
        out = deepeval.tool_deepeval(op="testcase_show", name="show-tc")
        self.assertIn("show-tc", out)

    def test_show_missing_testcase(self):
        out = deepeval.tool_deepeval(op="testcase_show", name="ghost-tc")
        self.assertIn("❌", out)

    def test_remove_testcase(self):
        deepeval.tool_deepeval(op="testcase_add", name="remove-tc",
                                input_text="hi", output_text="hello")
        out = deepeval.tool_deepeval(op="testcase_remove", name="remove-tc")
        self.assertIn("removed", out)

    def test_remove_missing_testcase(self):
        out = deepeval.tool_deepeval(op="testcase_remove", name="ghost-tc")
        self.assertIn("❌", out)


class DatasetTests(DeepevalCase):
    def test_add_dataset(self):
        out = deepeval.tool_deepeval(op="dataset_add", name="ds-1",
                                      description="Test dataset")
        self.assertIn("ds-1", out)
        self.assertIn("add kiya", out.lower())

    def test_add_dataset_empty_name(self):
        out = deepeval.tool_deepeval(op="dataset_add", name="")
        self.assertIn("❌", out)

    def test_list_datasets(self):
        deepeval.tool_deepeval(op="dataset_add", name="list-ds",
                                description="desc")
        out = deepeval.tool_deepeval(op="datasets")
        self.assertIn("list-ds", out)

    def test_show_dataset(self):
        deepeval.tool_deepeval(op="dataset_add", name="show-ds",
                                description="desc")
        out = deepeval.tool_deepeval(op="dataset_show", name="show-ds")
        self.assertIn("show-ds", out)

    def test_show_missing_dataset(self):
        out = deepeval.tool_deepeval(op="dataset_show", name="ghost-ds")
        self.assertIn("❌", out)

    def test_remove_dataset(self):
        deepeval.tool_deepeval(op="dataset_add", name="remove-ds",
                                description="desc")
        out = deepeval.tool_deepeval(op="dataset_remove", name="remove-ds")
        self.assertIn("removed", out)

    def test_remove_missing_dataset(self):
        out = deepeval.tool_deepeval(op="dataset_remove", name="ghost-ds")
        self.assertIn("❌", out)


class EvaluateRedteamTests(DeepevalCase):
    def test_evaluate(self):
        deepeval.tool_deepeval(op="metric_add", name="eval-metric",
                                metric_type="answer_relevancy")
        deepeval.tool_deepeval(op="testcase_add", name="eval-tc",
                                input_text="Q?", output_text="A")
        out = deepeval.tool_deepeval(op="evaluate",
                                      metric_name="eval-metric",
                                      testcase_name="eval-tc")
        self.assertIn("evaluate kiya", out.lower())

    def test_evaluate_missing_metric(self):
        out = deepeval.tool_deepeval(op="evaluate",
                                      metric_name="ghost-metric",
                                      testcase_name="any-tc")
        self.assertIn("❌", out)

    def test_evaluate_missing_testcase(self):
        deepeval.tool_deepeval(op="metric_add", name="eval-metric2",
                                metric_type="faithfulness")
        out = deepeval.tool_deepeval(op="evaluate",
                                      metric_name="eval-metric2",
                                      testcase_name="ghost-tc")
        self.assertIn("❌", out)

    def test_redteam(self):
        deepeval.tool_deepeval(op="testcase_add", name="rt-tc",
                                input_text="hi", output_text="hello")
        out = deepeval.tool_deepeval(op="redteam",
                                      testcase_name="rt-tc",
                                      attack_type="prompt_injection")
        self.assertIn("redteam kiya", out.lower())

    def test_redteam_bad_attack(self):
        deepeval.tool_deepeval(op="testcase_add", name="rt-tc2",
                                input_text="hi", output_text="hello")
        out = deepeval.tool_deepeval(op="redteam",
                                      testcase_name="rt-tc2",
                                      attack_type="bad_attack")
        self.assertIn("❌", out)


class StatsReportTests(DeepevalCase):
    def test_stats(self):
        deepeval.tool_deepeval(op="metric_add", name="stats-metric",
                                metric_type="answer_relevancy")
        out = deepeval.tool_deepeval(op="stats")
        self.assertIn("metrics", out.lower())

    def test_report(self):
        deepeval.tool_deepeval(op="metric_add", name="report-metric",
                                metric_type="faithfulness")
        deepeval.tool_deepeval(op="testcase_add", name="report-tc",
                                input_text="hi", output_text="hello")
        deepeval.tool_deepeval(op="evaluate", metric_name="report-metric",
                                testcase_name="report-tc")
        out = deepeval.tool_deepeval(op="report")
        self.assertIn("evaluations", out.lower())

    def test_clean_dry(self):
        out = deepeval.tool_deepeval(op="clean")
        self.assertIn("DRY-RUN", out)

    def test_clean_confirm(self):
        deepeval.tool_deepeval(op="metric_add", name="clean-metric",
                                metric_type="answer_relevancy")
        out = deepeval.tool_deepeval(op="clean", confirm="yes")
        self.assertIn("metrics_dropped", out)


class DispatcherTests(DeepevalCase):
    def test_non_prefix(self):
        self.assertIsNone(deepeval.handle_deepeval_command("shap check"))
        self.assertIsNone(deepeval.handle_deepeval_command("optuna check"))

    def test_deepeval_route(self):
        self.assertIn("DEEPEVAL LAYER", deepeval.handle_deepeval_command("deepeval"))

    def test_metrics_route(self):
        self.assertIn("METRICS", deepeval.handle_deepeval_command("deepeval metrics"))

    def test_testcases_route(self):
        self.assertIn("TESTCASES", deepeval.handle_deepeval_command("deepeval testcases"))

    def test_datasets_route(self):
        self.assertIn("DATASETS", deepeval.handle_deepeval_command("deepeval datasets"))

    def test_metric_add_route(self):
        self.assertIn("add kiya", deepeval.handle_deepeval_command(
            "deepeval metric add route-metric answer_relevancy").lower())

    def test_testcase_add_route(self):
        self.assertIn("add kiya", deepeval.handle_deepeval_command(
            "deepeval testcase add route-tc hello world").lower())

    def test_evaluate_route(self):
        deepeval.handle_deepeval_command("deepeval metric add route-em answer_relevancy")
        deepeval.handle_deepeval_command("deepeval testcase add route-et \"q\" \"a\"")
        self.assertIn("evaluate kiya", deepeval.handle_deepeval_command(
            "deepeval evaluate route-em route-et").lower())

    def test_redteam_route(self):
        deepeval.handle_deepeval_command("deepeval testcase add route-rt \"hi\" \"hello\"")
        self.assertIn("redteam kiya", deepeval.handle_deepeval_command(
            "deepeval redteam route-rt prompt_injection").lower())

    def test_stats_route(self):
        self.assertIn("metrics", deepeval.handle_deepeval_command("deepeval stats"))

    def test_report_route(self):
        self.assertIn("evaluations", deepeval.handle_deepeval_command("deepeval report"))

    def test_clean_route(self):
        self.assertIn("DRY-RUN", deepeval.handle_deepeval_command("deepeval clean"))

    def test_unknown_sub(self):
        self.assertIn("deepeval ops", deepeval.handle_deepeval_command("deepeval bogus"))


class NeverRaisesTests(DeepevalCase):
    def test_never_raises(self):
        for kw in ({"op": "metric_show", "name": "ghost"},
                   {"op": "evaluate", "metric_name": "ghost", "testcase_name": "ghost"},
                   {"op": "redteam", "testcase_name": "ghost", "attack_type": "prompt_injection"}):
            out = deepeval.tool_deepeval(**kw)
            self.assertIn("❌", out)


if __name__ == "__main__":
    unittest.main()
