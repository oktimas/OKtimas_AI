import builtins
import unittest
from unittest.mock import patch

from brain import xgboost_official_adapter as adapter


class _FakeEstimator:
    def fit(self, X, y):
        self.training_rows = len(X)
        self.targets = y

    def predict(self, X):
        return [row[0] + 1 for row in X]


class XGBoostOfficialAdapterTests(unittest.TestCase):
    def test_info_describes_optional_official_package_without_loading(self):
        with patch.object(adapter, "_load_models") as load:
            info = adapter.xgboost_official_tool()
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertEqual(info["optional_extra"], "xgboost-official")
        self.assertEqual(info["bounds"]["threads"], 1)
        load.assert_not_called()

    def test_fit_predict_uses_allowlisted_factory_without_persistence(self):
        def fake_models():
            return {"regressor": _FakeEstimator}

        with patch.object(adapter, "_load_models", side_effect=fake_models) as load:
            result = adapter.xgboost_official_tool(
                op="fit_predict",
                model_name="regressor",
                X_json="[[1],[2],[3]]",
                y_json="[2,3,4]",
                predict_X_json="[[4]]",
            )
        self.assertEqual(result["predictions"], [5])
        self.assertEqual(result["training_rows"], 3)
        self.assertEqual(result["random_state"], 42)
        self.assertFalse(result["model_persistence"])
        load.assert_called_once_with()

    def test_bad_inputs_fail_before_loading_package(self):
        with patch.object(adapter, "_load_models") as load:
            with self.assertRaises(ValueError):
                adapter.xgboost_official_tool(
                    op="fit_predict",
                    model_name="unknown",
                    X_json="[[1],[2]]",
                    y_json="[1,2]",
                    predict_X_json="[[3]]",
                )
            with self.assertRaises(ValueError):
                adapter.xgboost_official_tool(
                    op="fit_predict",
                    model_name="regressor",
                    X_json="[[1],[NaN]]",
                    y_json="[1,2]",
                    predict_X_json="[[3]]",
                )
            with self.assertRaises(ValueError):
                adapter.xgboost_official_tool(
                    op="fit_predict",
                    model_name="classifier",
                    X_json="[[1],[2]]",
                    y_json='["same","same"]',
                    predict_X_json="[[3]]",
                )
        load.assert_not_called()

    def test_missing_official_dependency_has_an_explicit_error(self):
        real_import = builtins.__import__

        def import_without_xgboost(name, *args, **kwargs):
            if name == "xgboost":
                raise ModuleNotFoundError("blocked for test")
            return real_import(name, *args, **kwargs)

        with patch("builtins.__import__", side_effect=import_without_xgboost):
            with self.assertRaisesRegex(RuntimeError, "xgboost-official"):
                adapter._load_models()


if __name__ == "__main__":
    unittest.main()
