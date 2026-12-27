"""xgboost layer tests (repo #17, Apache-2.0 port).
Offline + deterministic: state/audit tmp mein, zero network.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import xgboost_layer as xgb


class XgbCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        base = Path(self.tmp.name)
        self._saved = {k: os.environ.get(k) for k in (
            "OKTIMAS_XGBOOST_STATE",
            "OKTIMAS_XGBOOST_AUDIT_LOG")}
        os.environ["OKTIMAS_XGBOOST_STATE"] = str(base / "xgb_state.json")
        os.environ["OKTIMAS_XGBOOST_AUDIT_LOG"] = str(
            base / "xgb_audit.jsonl")

    def _restore(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


class StateTests(XgbCase):
    def test_fresh_state(self):
        s = xgb.load_state()
        self.assertEqual(s["version"], 1)
        self.assertEqual(s["models"], {})
        self.assertEqual(s["runs"], [])

    def test_models_available(self):
        self.assertIn("xgb_classifier", xgb.AVAILABLE_MODELS)
        self.assertIn("xgb_regressor", xgb.AVAILABLE_MODELS)
        self.assertEqual(xgb.AVAILABLE_MODELS["xgb_classifier"],
                         "classifier")
        self.assertEqual(xgb.AVAILABLE_MODELS["xgb_regressor"],
                         "regressor")


class ClassifierTests(XgbCase):
    def test_xgb_classifier_fit_predict(self):
        X = [[0.0], [1.0], [2.0], [3.0], [4.0], [5.0]]
        y = [0.0, 0.0, 0.0, 1.0, 1.0, 1.0]
        model = xgb._GBDT(n_estimators=20, learning_rate=0.3,
                          max_depth=2, is_classifier=True,
                          random_state=42)
        model.fit(X, y)
        preds = model.predict(X)
        self.assertEqual(len(preds), 6)
        self.assertTrue(all(p in (0.0, 1.0) for p in preds))

    def test_xgb_classifier_accuracy(self):
        X = [[0.0], [1.0], [2.0], [3.0], [4.0], [5.0]]
        y = [0.0, 0.0, 0.0, 1.0, 1.0, 1.0]
        model = xgb._GBDT(n_estimators=30, learning_rate=0.3,
                          max_depth=2, is_classifier=True,
                          random_state=42)
        model.fit(X, y)
        preds = model.predict(X)
        acc = xgb.accuracy_score(y, preds)
        self.assertGreaterEqual(acc, 0.5)

    def test_feature_importance(self):
        X = [[0.0, 1.0], [1.0, 0.0], [2.0, 1.0], [3.0, 0.0]]
        y = [0.0, 1.0, 0.0, 1.0]
        model = xgb._GBDT(n_estimators=10, learning_rate=0.3,
                          max_depth=2, is_classifier=True,
                          random_state=42)
        model.fit(X, y)
        fi = model.get_feature_importance()
        self.assertIsInstance(fi, dict)


class RegressorTests(XgbCase):
    def test_xgb_regressor_fit_predict(self):
        X = [[1.0], [2.0], [3.0], [4.0], [5.0]]
        y = [2.0, 4.0, 6.0, 8.0, 10.0]
        model = xgb._GBDT(n_estimators=30, learning_rate=0.3,
                          max_depth=3, is_classifier=False,
                          random_state=42)
        model.fit(X, y)
        preds = model.predict(X)
        self.assertEqual(len(preds), 5)
        mse = xgb.mean_squared_error(y, preds)
        self.assertLess(mse, 10.0)

    def test_xgb_regressor_r2(self):
        X = [[1.0], [2.0], [3.0], [4.0], [5.0]]
        y = [2.0, 4.0, 6.0, 8.0, 10.0]
        model = xgb._GBDT(n_estimators=30, learning_rate=0.3,
                          max_depth=3, is_classifier=False,
                          random_state=42)
        model.fit(X, y)
        preds = model.predict(X)
        r2 = xgb.r2_score(y, preds)
        self.assertGreater(r2, 0.0)


class MetricsTests(XgbCase):
    def test_accuracy(self):
        self.assertEqual(xgb.accuracy_score([1, 0, 1], [1, 0, 1]), 1.0)
        self.assertEqual(xgb.accuracy_score([1, 0, 1], [0, 0, 1]), 2 / 3)

    def test_f1(self):
        self.assertAlmostEqual(xgb.f1_score([1, 1, 0], [1, 0, 0]), 2 / 3,
                               places=2)

    def test_mse_mae_r2(self):
        y_true = [1.0, 2.0, 3.0]
        y_pred = [1.0, 2.0, 3.0]
        self.assertEqual(xgb.mean_squared_error(y_true, y_pred), 0.0)
        self.assertEqual(xgb.mean_absolute_error(y_true, y_pred), 0.0)
        self.assertEqual(xgb.r2_score(y_true, y_pred), 1.0)


class ToolTests(XgbCase):
    def test_check_op(self):
        self.assertIn("XGBOOST LAYER", xgb.tool_xgboost(op="check"))

    def test_version_op(self):
        self.assertIn("v1.0.0", xgb.tool_xgboost(op="version"))

    def test_models_op(self):
        out = xgb.tool_xgboost(op="models")
        self.assertIn("xgb_classifier", out)
        self.assertIn("xgb_regressor", out)
        self.assertIn("classifier", out)
        self.assertIn("regressor", out)

    def test_fit_op(self):
        out = xgb.tool_xgboost(op="fit", model_name="xgb_classifier",
                               X_json="[[0.0],[1.0],[2.0],[3.0]]",
                               y_json="[0.0,0.0,1.0,1.0]")
        self.assertIn("✅", out)
        self.assertIn("xgb_classifier", out)

    def test_fit_bad_model(self):
        out = xgb.tool_xgboost(op="fit", model_name="ghost_model",
                               X_json="[[1.0]]", y_json="[1.0]")
        self.assertIn("❌", out)

    def test_fit_missing_args(self):
        out = xgb.tool_xgboost(op="fit", model_name="xgb_classifier",
                               X_json="", y_json="")
        self.assertIn("❌", out)

    def test_predict_op(self):
        out = xgb.tool_xgboost(op="predict", model_id="ghost",
                               X_json="[[1.0]]")
        self.assertIn("❌", out)

    def test_score_op(self):
        out = xgb.tool_xgboost(op="score", model_id="ghost",
                               X_json="[[1.0]]", y_json="[1.0]")
        self.assertIn("❌", out)

    def test_importance_op(self):
        out = xgb.tool_xgboost(op="importance", model_id="ghost")
        self.assertIn("❌", out)

    def test_clean_dry(self):
        out = xgb.tool_xgboost(op="clean")
        self.assertIn("DRY-RUN", out)

    def test_never_raises(self):
        for kw in ({"op": "predict", "model_id": "ghost", "X_json": "[[1]]"},
                   {"op": "score", "model_id": "ghost", "X_json": "[[1]]",
                    "y_json": "[1]"},
                   {"op": "importance", "model_id": "ghost"},
                   {"op": "fit", "model_name": "bad", "X_json": "",
                    "y_json": ""}):
            out = xgb.tool_xgboost(**kw)
            self.assertIn("❌", out)


class DispatcherTests(XgbCase):
    def test_non_prefix(self):
        self.assertIsNone(xgb.handle_xgboost_command("langfuse check"))
        self.assertIsNone(xgb.handle_xgboost_command("sklearn check"))

    def test_xgboost_route(self):
        self.assertIn("XGBOOST LAYER", xgb.handle_xgboost_command("xgboost"))

    def test_xgb_alias(self):
        self.assertIn("XGBOOST LAYER", xgb.handle_xgboost_command("xgb check"))

    def test_fit_route(self):
        self.assertIn("✅", xgb.handle_xgboost_command(
            "xgboost fit xgb_classifier [[0.0],[1.0],[2.0],[3.0]] [0.0,0.0,1.0,1.0]"))

    def test_models_route(self):
        self.assertIn("AVAILABLE MODELS",
                      xgb.handle_xgboost_command("xgboost models"))

    def test_stats_route(self):
        self.assertIn("models", xgb.handle_xgboost_command("xgboost stats"))

    def test_report_route(self):
        self.assertIn("khaali", xgb.handle_xgboost_command("xgboost report"))

    def test_clean_route(self):
        self.assertIn("DRY-RUN", xgb.handle_xgboost_command("xgboost clean"))

    def test_unknown_sub(self):
        self.assertIn("xgboost ops", xgb.handle_xgboost_command("xgboost bogus"))


if __name__ == "__main__":
    unittest.main()
