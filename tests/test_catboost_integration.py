import unittest
from unittest.mock import patch

from brain import catboost_integration as integration


class _FakeEstimator:
    instance = None

    def __init__(self, **options):
        self.options = options
        self.__class__.instance = self

    def fit(self, X, y):
        self.fitted_X = X
        self.fitted_y = y

    def predict(self, X):
        return [[label] for label in self.fitted_y]

    def get_feature_importance(self):
        return [0.75, 0.25]


class CatBoostIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.X = [[1, 2], [2, 1], [3, 5]]
        self.y = [3, 3, 8]

    def test_info_does_not_require_optional_dependency(self):
        with patch.object(integration, "_CATBOOST_AVAILABLE", False):
            info = integration.catboost_tool()
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertFalse(info["available"])
        self.assertEqual(info["network"], "not used")

    def test_validation_fails_before_loading_optional_runtime(self):
        with patch.object(integration, "_catboost_components") as load:
            with self.assertRaises(ValueError):
                integration.catboost_tool(op="fit_predict", X=[[1], [True]], y=[1, 2])
            with self.assertRaises(ValueError):
                integration.catboost_tool(
                    op="fit_predict", X=self.X, y=self.y, iterations=501
                )
            with self.assertRaises(ValueError):
                integration.catboost_tool(
                    op="fit_predict", X=self.X, y=[1, 1, 1], task="classification"
                )
        load.assert_not_called()

    def test_fit_predict_fails_explicitly_when_optional_package_is_missing(self):
        with patch.object(integration, "_CATBOOST_AVAILABLE", False):
            with self.assertRaisesRegex(RuntimeError, "optional `catboost` extra"):
                integration.catboost_tool(op="fit_predict", X=self.X, y=self.y)

    def test_fit_predict_is_local_bounded_and_honestly_in_sample(self):
        with patch.object(
            integration, "_catboost_components", return_value=(_FakeEstimator, _FakeEstimator)
        ):
            result = integration.catboost_tool(
                op="fit_predict", X=self.X, y=self.y, iterations=20, depth=4
            )
        model = _FakeEstimator.instance
        self.assertEqual(result["rows_trained"], 3)
        self.assertEqual(result["evaluation"], "in-sample only; not a generalization score")
        self.assertEqual(result["predictions"], self.y)
        self.assertEqual(result["feature_importance"][0]["feature_index"], 0)
        self.assertEqual(model.options["thread_count"], 1)
        self.assertFalse(model.options["allow_writing_files"])
        self.assertEqual(model.options["iterations"], 20)


if __name__ == "__main__":
    unittest.main()
