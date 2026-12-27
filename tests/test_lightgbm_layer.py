"""LightGBM layer tests (repo #18, MIT port).
Offline + deterministic: state/audit tmp mein, zero network.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import lightgbm_layer as lgb


class LgbCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        base = Path(self.tmp.name)
        self._saved = {k: os.environ.get(k) for k in (
            "OKTIMAS_LIGHTGBM_STATE",
            "OKTIMAS_LIGHTGBM_AUDIT_LOG")}
        os.environ["OKTIMAS_LIGHTGBM_STATE"] = str(base / "lgb_state.json")
        os.environ["OKTIMAS_LIGHTGBM_AUDIT_LOG"] = str(
            base / "lgb_audit.jsonl")

    def _restore(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


class StateTests(LgbCase):
    def test_fresh_state(self):
        s = lgb.load_state()
        self.assertEqual(s["version"], 1)
        self.assertEqual(s["models"], {})
        self.assertEqual(s["runs"], [])

    def test_models_available(self):
        self.assertIn("lgbm_classifier", lgb.AVAILABLE_MODELS)
        self.assertIn("lgbm_regressor", lgb.AVAILABLE_MODELS)
        self.assertEqual(lgb.AVAILABLE_MODELS["lgbm_classifier"],
                         "classifier")
        self.assertEqual(lgb.AVAILABLE_MODELS["lgbm_regressor"],
                         "regressor")


class ClassifierTests(LgbCase):
    def test_lgbm_classifier_fit_predict(self):
        X = [[0.0], [1.0], [2.0], [3.0], [4.0], [5.0]]
        y = [0.0, 0.0, 0.0, 1.0, 1.0, 1.0]
        model = lgb._LightGBM(n_estimators=20, learning_rate=0.3,
                              num_leaves=4, max_depth=2,
                              min_child_samples=1, is_classifier=True,
                              random_state=42)
        model.fit(X, y)
        preds = model.predict(X)
        self.assertEqual(len(preds), 6)
        self.assertTrue(all(p in (0.0, 1.0) for p in preds))

    def test_lgbm_classifier_accuracy(self):
        X = [[0.0], [1.0], [2.0], [3.0], [4.0], [5.0]]
        y = [0.0, 0.0, 0.0, 1.0, 1.0, 1.0]
        model = lgb._LightGBM(n_estimators=30, learning_rate=0.3,
                              num_leaves=4, max_depth=2,
                              min_child_samples=1, is_classifier=True,
                              random_state=42)
        model.fit(X, y)
        preds = model.predict(X)
        acc = lgb.accuracy_score(y, preds)
        self.assertGreaterEqual(acc, 0.5)

    def test_feature_importance(self):
        X = [[0.0, 1.0], [1.0, 0.0], [2.0, 1.0], [3.0, 0.0]]
        y = [0.0, 1.0, 0.0, 1.0]
        model = lgb._LightGBM(n_estimators=10, learning_rate=0.3,
                              num_leaves=4, max_depth=2,
                              min_child_samples=1, is_classifier=True,
                              random_state=42)
        model.fit(X, y)
        fi = model.get_feature_importance()
        self.assertIsInstance(fi, dict)


class RegressorTests(LgbCase):
    def test_lgbm_regressor_fit_predict(self):
        X = [[1.0], [2.0], [3.0], [4.0], [5.0]]
        y = [2.0, 4.0, 6.0, 8.0, 10.0]
        model = lgb._LightGBM(n_estimators=30, learning_rate=0.3,
                              num_leaves=8, max_depth=-1,
                              min_child_samples=1, is_classifier=False,
                              random_state=42)
        model.fit(X, y)
        preds = model.predict(X)
        self.assertEqual(len(preds), 5)
        mse = lgb.mean_squared_error(y, preds)
        self.assertLess(mse, 10.0)

    def test_lgbm_regressor_r2(self):
        X = [[1.0], [2.0], [3.0], [4.0], [5.0]]
        y = [2.0, 4.0, 6.0, 8.0, 10.0]
        model = lgb._LightGBM(n_estimators=30, learning_rate=0.3,
                              num_leaves=8, max_depth=-1,
                              min_child_samples=1, is_classifier=False,
                              random_state=42)
        model.fit(X, y)
        preds = model.predict(X)
        r2 = lgb.r2_score(y, preds)
        self.assertGreater(r2, 0.0)


class MetricsTests(LgbCase):
    def test_accuracy(self):
        self.assertEqual(lgb.accuracy_score([1, 0, 1], [1, 0, 1]), 1.0)
        self.assertEqual(lgb.accuracy_score([1, 0, 1], [0, 0, 1]), 2 / 3)

    def test_f1(self):
        self.assertAlmostEqual(lgb.f1_score([1, 1, 0], [1, 0, 0]), 2 / 3,
                               places=2)

    def test_mse_mae_r2(self):
        y_true = [1.0, 2.0, 3.0]
        y_pred = [1.0, 2.0, 3.0]
        self.assertEqual(lgb.mean_squared_error(y_true, y_pred), 0.0)
        self.assertEqual(lgb.mean_absolute_error(y_true, y_pred), 0.0)
        self.assertEqual(lgb.r2_score(y_true, y_pred), 1.0)


class ToolTests(LgbCase):
    def test_check_op(self):
        self.assertIn("LIGHTGBM LAYER", lgb.tool_lightgbm(op="check"))

    def test_version_op(self):
        self.assertIn("v1.0.0", lgb.tool_lightgbm(op="version"))

    def test_models_op(self):
        out = lgb.tool_lightgbm(op="models")
        self.assertIn("lgbm_classifier", out)
        self.assertIn("lgbm_regressor", out)
        self.assertIn("classifier", out)
        self.assertIn("regressor", out)

    def test_fit_op(self):
        out = lgb.tool_lightgbm(op="fit", model_name="lgbm_classifier",
                                X_json="[[0.0],[1.0],[2.0],[3.0]]",
                                y_json="[0.0,0.0,1.0,1.0]")
        self.assertIn("✅", out)
        self.assertIn("lgbm_classifier", out)

    def test_fit_bad_model(self):
        out = lgb.tool_lightgbm(op="fit", model_name="ghost_model",
                                X_json="[[1.0]]", y_json="[1.0]")
        self.assertIn("❌", out)

    def test_fit_missing_args(self):
        out = lgb.tool_lightgbm(op="fit", model_name="lgbm_classifier",
                                X_json="", y_json="")
        self.assertIn("❌", out)

    def test_predict_op(self):
        out = lgb.tool_lightgbm(op="predict", model_id="ghost",
                                X_json="[[1.0]]")
        self.assertIn("❌", out)

    def test_score_op(self):
        out = lgb.tool_lightgbm(op="score", model_id="ghost",
                                X_json="[[1.0]]", y_json="[1.0]")
        self.assertIn("❌", out)

    def test_importance_op(self):
        out = lgb.tool_lightgbm(op="importance", model_id="ghost")
        self.assertIn("❌", out)

    def test_clean_dry(self):
        out = lgb.tool_lightgbm(op="clean")
        self.assertIn("DRY-RUN", out)

    def test_never_raises(self):
        for kw in ({"op": "predict", "model_id": "ghost", "X_json": "[[1]]"},
                   {"op": "score", "model_id": "ghost", "X_json": "[[1]]",
                    "y_json": "[1]"},
                   {"op": "importance", "model_id": "ghost"},
                   {"op": "fit", "model_name": "bad", "X_json": "",
                    "y_json": ""}):
            out = lgb.tool_lightgbm(**kw)
            self.assertIn("❌", out)


class DispatcherTests(LgbCase):
    def test_non_prefix(self):
        self.assertIsNone(lgb.handle_lightgbm_command("langfuse check"))
        self.assertIsNone(lgb.handle_lightgbm_command("sklearn check"))

    def test_lightgbm_route(self):
        self.assertIn("LIGHTGBM LAYER", lgb.handle_lightgbm_command("lightgbm"))

    def test_lgbm_alias(self):
        self.assertIn("LIGHTGBM LAYER", lgb.handle_lightgbm_command("lgbm check"))

    def test_fit_route(self):
        self.assertIn("✅", lgb.handle_lightgbm_command(
            "lightgbm fit lgbm_classifier [[0.0],[1.0],[2.0],[3.0]] "
            "[0.0,0.0,1.0,1.0]"))

    def test_models_route(self):
        self.assertIn("AVAILABLE MODELS",
                      lgb.handle_lightgbm_command("lightgbm models"))

    def test_stats_route(self):
        self.assertIn("models", lgb.handle_lightgbm_command("lightgbm stats"))

    def test_report_route(self):
        self.assertIn("khaali", lgb.handle_lightgbm_command("lightgbm report"))

    def test_clean_route(self):
        self.assertIn("DRY-RUN", lgb.handle_lightgbm_command("lightgbm clean"))

    def test_unknown_sub(self):
        self.assertIn("lightgbm ops", lgb.handle_lightgbm_command("lightgbm bogus"))


if __name__ == "__main__":
    unittest.main()
