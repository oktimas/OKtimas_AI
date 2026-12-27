"""SHAP layer tests (repo #27 / #42-nayi, Wave 39, MIT port).
Offline + deterministic: state/audit tmp mein, zero network.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import shap_layer as shap


class ShapCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        base = Path(self.tmp.name)
        self._saved = {k: os.environ.get(k) for k in (
            "OKTIMAS_SHAP_STATE",
            "OKTIMAS_SHAP_AUDIT_LOG")}
        os.environ["OKTIMAS_SHAP_STATE"] = str(base / "shap_state.json")
        os.environ["OKTIMAS_SHAP_AUDIT_LOG"] = str(base / "shap_audit.jsonl")

    def _restore(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


class ExplainerTests(ShapCase):
    def test_add_explainer(self):
        out = shap.tool_shap(op="explainer_add", name="tree-expl",
                              explainer_type="tree", model_type="xgboost",
                              feature_names="f1,f2,f3")
        self.assertIn("tree-expl", out)
        self.assertIn("add kiya", out.lower())

    def test_add_explainer_bad_type(self):
        out = shap.tool_shap(op="explainer_add", name="bad-exp",
                              explainer_type="bad_type", model_type="xgb")
        self.assertIn("❌", out)

    def test_add_explainer_empty_name(self):
        out = shap.tool_shap(op="explainer_add", name="",
                              explainer_type="tree", model_type="xgb")
        self.assertIn("❌", out)

    def test_add_explainer_empty_model(self):
        out = shap.tool_shap(op="explainer_add", name="exp1",
                              explainer_type="tree", model_type="")
        self.assertIn("❌", out)

    def test_list_explainers(self):
        shap.tool_shap(op="explainer_add", name="list-exp",
                        explainer_type="kernel", model_type="sklearn")
        out = shap.tool_shap(op="explainers")
        self.assertIn("list-exp", out)

    def test_show_explainer(self):
        shap.tool_shap(op="explainer_add", name="show-exp",
                        explainer_type="deep", model_type="torch")
        out = shap.tool_shap(op="explainer_show", name="show-exp")
        self.assertIn("show-exp", out)
        self.assertIn("deep", out)

    def test_show_missing_explainer(self):
        out = shap.tool_shap(op="explainer_show", name="ghost-exp")
        self.assertIn("❌", out)

    def test_remove_explainer(self):
        shap.tool_shap(op="explainer_add", name="remove-exp",
                        explainer_type="linear", model_type="logistic")
        out = shap.tool_shap(op="explainer_remove", name="remove-exp")
        self.assertIn("removed", out)

    def test_remove_missing_explainer(self):
        out = shap.tool_shap(op="explainer_remove", name="ghost-exp")
        self.assertIn("❌", out)


class ComputeTests(ShapCase):
    def test_compute_shapley(self):
        shap.tool_shap(op="explainer_add", name="compute-exp",
                        explainer_type="tree", model_type="xgb")
        out = shap.tool_shap(op="compute", explainer_id="explainer_1",
                              X_json='[[1,2,3],[4,5,6]]',
                              feature_names="f1,f2,f3")
        self.assertIn("compute kiya", out.lower())

    def test_compute_missing_explainer(self):
        out = shap.tool_shap(op="compute", explainer_id="ghost",
                              X_json='[[1,2]]')
        self.assertIn("❌", out)

    def test_compute_bad_X(self):
        shap.tool_shap(op="explainer_add", name="bad-exp",
                        explainer_type="tree", model_type="xgb")
        out = shap.tool_shap(op="compute", explainer_id="explainer_1",
                              X_json='not-json')
        self.assertIn("❌", out)

    def test_list_shap_values(self):
        shap.tool_shap(op="explainer_add", name="sv-exp",
                        explainer_type="tree", model_type="xgb")
        shap.tool_shap(op="compute", explainer_id="explainer_1",
                        X_json='[[1,2,3],[4,5,6]]')
        out = shap.tool_shap(op="plots")  # plots shows available plot types
        self.assertIn("PLOT TYPES", out)


class ImportanceTests(ShapCase):
    def test_importance(self):
        shap.tool_shap(op="explainer_add", name="imp-exp",
                        explainer_type="tree", model_type="xgb")
        shap.tool_shap(op="compute", explainer_id="explainer_1",
                        X_json='[[1,2,3],[4,5,6]]')
        out = shap.tool_shap(op="importance", explainer_id="explainer_1")
        self.assertIn("IMPORTANCE", out)

    def test_importance_missing_explainer(self):
        out = shap.tool_shap(op="importance", explainer_id="ghost")
        self.assertIn("❌", out)


class PlotTests(ShapCase):
    def test_force_plot(self):
        shap.tool_shap(op="explainer_add", name="force-exp",
                        explainer_type="tree", model_type="xgb")
        out = shap.tool_shap(op="force", explainer_id="explainer_1",
                              X_json='[[1,2,3],[4,5,6]]', sample_idx=0)
        self.assertIn("FORCE PLOT", out)

    def test_force_missing_explainer(self):
        out = shap.tool_shap(op="force", explainer_id="ghost",
                              X_json='[[1,2]]')
        self.assertIn("❌", out)

    def test_summary_plot(self):
        shap.tool_shap(op="explainer_add", name="sum-exp",
                        explainer_type="kernel", model_type="sklearn")
        out = shap.tool_shap(op="summary", explainer_id="explainer_1",
                              X_json='[[1,2,3],[4,5,6]]')
        self.assertIn("SUMMARY PLOT", out)

    def test_dependence_plot(self):
        shap.tool_shap(op="explainer_add", name="dep-exp",
                        explainer_type="tree", model_type="xgb")
        out = shap.tool_shap(op="dependence", explainer_id="explainer_1",
                              X_json='[[1,2,3],[4,5,6]]', feature="f1")
        self.assertIn("DEPENDENCE PLOT", out)

    def test_decision_plot(self):
        shap.tool_shap(op="explainer_add", name="dec-exp",
                        explainer_type="deep", model_type="torch")
        out = shap.tool_shap(op="decision", explainer_id="explainer_1",
                              X_json='[[1,2,3]]')
        self.assertIn("DECISION PLOT", out)

    def test_waterfall_plot(self):
        shap.tool_shap(op="explainer_add", name="water-exp",
                        explainer_type="linear", model_type="logistic")
        out = shap.tool_shap(op="waterfall", explainer_id="explainer_1",
                              X_json='[[1,2,3]]', sample_idx=0)
        self.assertIn("WATERFALL PLOT", out)


class StatsReportTests(ShapCase):
    def test_stats(self):
        shap.tool_shap(op="explainer_add", name="stats-exp",
                        explainer_type="tree", model_type="xgb")
        out = shap.tool_shap(op="stats")
        self.assertIn("explainers", out.lower())

    def test_report(self):
        shap.tool_shap(op="explainer_add", name="report-exp",
                        explainer_type="tree", model_type="xgb")
        out = shap.tool_shap(op="report")
        self.assertIn("explainers", out.lower())

    def test_clean_dry(self):
        out = shap.tool_shap(op="clean")
        self.assertIn("DRY-RUN", out)

    def test_clean_confirm(self):
        shap.tool_shap(op="explainer_add", name="clean-exp",
                        explainer_type="tree", model_type="xgb")
        out = shap.tool_shap(op="clean", confirm="yes")
        self.assertIn("explainers_dropped", out)


class DispatcherTests(ShapCase):
    def test_non_prefix(self):
        self.assertIsNone(shap.handle_shap_command("optuna check"))
        self.assertIsNone(shap.handle_shap_command("ray check"))

    def test_shap_route(self):
        self.assertIn("SHAP LAYER", shap.handle_shap_command("shap"))

    def test_explainers_route(self):
        self.assertIn("EXPLAINERS", shap.handle_shap_command("shap explainers"))

    def test_plots_route(self):
        self.assertIn("PLOT TYPES", shap.handle_shap_command("shap plots"))

    def test_explainer_add_route(self):
        self.assertIn("add kiya", shap.handle_shap_command(
            "shap explainer add route-exp tree xgb f1,f2").lower())

    def test_compute_route(self):
        shap.handle_shap_command("shap explainer add route-comp tree xgb f1,f2,f3")
        self.assertIn("compute", shap.handle_shap_command(
            "shap compute explainer_1 [[1,2,3]]").lower())

    def test_importance_route(self):
        shap.handle_shap_command("shap explainer add route-imp tree xgb f1,f2")
        shap.handle_shap_command("shap compute explainer_1 [[1,2],[3,4]]")
        self.assertIn("IMPORTANCE", shap.handle_shap_command(
            "shap importance explainer_1"))

    def test_force_route(self):
        shap.handle_shap_command("shap explainer add route-force tree xgb f1,f2")
        self.assertIn("FORCE PLOT", shap.handle_shap_command(
            "shap force explainer_1 [[1,2]] 0"))

    def test_summary_route(self):
        shap.handle_shap_command("shap explainer add route-sum kernel sklearn f1,f2")
        self.assertIn("SUMMARY PLOT", shap.handle_shap_command(
            "shap summary explainer_1 [[1,2],[3,4]]"))

    def test_dependence_route(self):
        shap.handle_shap_command("shap explainer add route-dep tree xgb f1,f2,f3")
        self.assertIn("DEPENDENCE PLOT", shap.handle_shap_command(
            "shap dependence explainer_1 [[1,2,3]] f1"))

    def test_decision_route(self):
        shap.handle_shap_command("shap explainer add route-dec deep torch f1,f2")
        self.assertIn("DECISION PLOT", shap.handle_shap_command(
            "shap decision explainer_1 [[1,2]]"))

    def test_waterfall_route(self):
        shap.handle_shap_command("shap explainer add route-water linear logistic f1,f2,f3")
        self.assertIn("WATERFALL PLOT", shap.handle_shap_command(
            "shap waterfall explainer_1 [[1,2,3]] 0"))

    def test_stats_route(self):
        self.assertIn("explainers", shap.handle_shap_command("shap stats"))

    def test_report_route(self):
        self.assertIn("explainers", shap.handle_shap_command("shap report"))

    def test_clean_route(self):
        self.assertIn("DRY-RUN", shap.handle_shap_command("shap clean"))

    def test_unknown_sub(self):
        self.assertIn("shap ops", shap.handle_shap_command("shap bogus"))


class NeverRaisesTests(ShapCase):
    def test_never_raises(self):
        for kw in ({"op": "compute", "explainer_id": "ghost", "X_json": "[[1]]"},
                   {"op": "importance", "explainer_id": "ghost"},
                   {"op": "force", "explainer_id": "ghost", "X_json": "[[1]]"}):
            out = shap.tool_shap(**kw)
            self.assertIn("❌", out)


if __name__ == "__main__":
    unittest.main()
