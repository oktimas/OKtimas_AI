"""Tests for prophet integration."""

import unittest
import datetime
from unittest.mock import patch

from brain import prophet_integration as integration


class _Predictions:
    def __getitem__(self, columns):
        if columns != ["ds", "yhat", "yhat_lower", "yhat_upper"]:
            raise AssertionError("unexpected forecast columns")
        return self

    def to_dict(self, orient):
        if orient != "records":
            raise AssertionError("unexpected dataframe serialization mode")
        return [{
            "ds": datetime.date(2026, 1, 4),
            "yhat": 15.0,
            "yhat_lower": 13.0,
            "yhat_upper": 17.0,
        }]


class _ProphetModel:
    def fit(self, dataframe):
        self.dataframe = dataframe

    def make_future_dataframe(self, **options):
        self.future_options = options
        return ["future"]

    def predict(self, future):
        self.future = future
        return _Predictions()


class ProphetIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.rows = [
            {"ds": "2026-01-01", "y": 12},
            {"ds": "2026-01-02", "y": 13},
        ]

    def test_info_does_not_require_optional_dependency(self):
        with patch.object(integration, "_PROPHET_AVAILABLE", False):
            info = integration.prophet_tool()
        self.assertEqual(info["license"], "MIT")
        self.assertFalse(info["available"])
        self.assertEqual(info["network"], "not used")

    def test_validation_fails_before_loading_optional_runtime(self):
        with patch.object(integration, "_forecast_components") as load:
            with self.assertRaises(ValueError):
                integration.prophet_tool(op="forecast", series=self.rows, horizon=0)
            with self.assertRaises(ValueError):
                integration.prophet_tool(
                    op="forecast",
                    series=[
                        {"ds": "2026-01-01", "y": 1},
                        {"ds": "2026-01-02", "y": float("nan")},
                    ],
                )
        load.assert_not_called()

    def test_forecast_runs_offline_and_serializes_prediction_dates(self):
        model = _ProphetModel()
        with patch.object(
            integration, "_forecast_components", return_value=(lambda: model, lambda rows: rows)
        ):
            result = integration.prophet_tool(
                op="forecast", series=self.rows, horizon=2, freq="D"
            )
        self.assertEqual(result["forecast"][0]["ds"], "2026-01-04")
        self.assertEqual(result["forecast"][0]["yhat_lower"], 13.0)
        self.assertEqual(model.future_options, {
            "periods": 2, "freq": "D", "include_history": False
        })

    def test_forecaster_fails_explicitly_when_optional_package_is_missing(self):
        with patch.object(integration, "_PROPHET_AVAILABLE", False):
            with self.assertRaisesRegex(RuntimeError, "optional `prophet` extra"):
                integration.create_prophet_forecaster()
            with self.assertRaisesRegex(RuntimeError, "optional `prophet` extra"):
                integration.prophet_tool(op="forecast", series=self.rows)


if __name__ == "__main__":
    unittest.main()
