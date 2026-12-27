import unittest
from unittest.mock import patch

from brain import sklearn_official_adapter as adapter


class _FakeEstimator:
    def fit(self, X, y):
        self.training_rows = len(X)
        self.targets = y

    def predict(self, X):
        return [row[0] * 2 for row in X]


class SklearnOfficialAdapterTests(unittest.TestCase):
    def test_info_describes_official_optional_runtime_without_loading_it(self):
        with patch.object(adapter, "_load_models") as load:
            info = adapter.sklearn_official_tool()
        self.assertEqual(info["license"], "BSD-3-Clause")
        self.assertEqual(info["optional_extra"], "sklearn-official")
        self.assertFalse(info["model_persistence"])
        load.assert_not_called()

    def test_fit_predict_uses_allowlisted_factory_and_does_not_persist(self):
        factory = lambda: _FakeEstimator()
        with patch.object(
            adapter, "_load_models", return_value={"linear_regression": factory}
        ) as load:
            result = adapter.sklearn_official_tool(
                op="fit_predict",
                model_name="linear_regression",
                X_json="[[1],[2],[3]]",
                y_json="[2,4,6]",
                predict_X_json="[[4],[5]]",
            )
        self.assertEqual(result["predictions"], [8, 10])
        self.assertEqual(result["training_rows"], 3)
        self.assertEqual(result["prediction_rows"], 2)
        self.assertFalse(result["model_persistence"])
        load.assert_called_once_with(3)

    def test_invalid_inputs_fail_before_loading_optional_dependency(self):
        with patch.object(adapter, "_load_models") as load:
            with self.assertRaises(ValueError):
                adapter.sklearn_official_tool(
                    op="fit_predict",
                    model_name="unknown",
                    X_json="[[1],[2]]",
                    y_json="[1,2]",
                    predict_X_json="[[3]]",
                )
            with self.assertRaises(ValueError):
                adapter.sklearn_official_tool(
                    op="fit_predict",
                    model_name="linear_regression",
                    X_json="[[1],[NaN]]",
                    y_json="[1,2]",
                    predict_X_json="[[3]]",
                )
            with self.assertRaises(ValueError):
                adapter.sklearn_official_tool(
                    op="fit_predict",
                    model_name="linear_regression",
                    X_json="[[1],[2]]",
                    y_json="[1]",
                    predict_X_json="[[3]]",
                )
        load.assert_not_called()


if __name__ == "__main__":
    unittest.main()
