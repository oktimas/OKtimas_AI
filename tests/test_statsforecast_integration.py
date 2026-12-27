import datetime
import unittest
from unittest.mock import patch

from brain import statsforecast_integration as integration


class _ForecastModel:
    def __init__(self, **options):
        self.options = options


class _ForecastResult:
    def to_dict(self, orient):
        if orient != "records":
            raise AssertionError("unexpected dataframe serialization mode")
        return [{"unique_id": "series-a", "ds": datetime.date(2026, 1, 4), "AutoARIMA": 4.5}]


class _ForecastRunner:
    def __init__(self, **options):
        self.options = options

    def forecast(self, **options):
        self.forecast_options = options
        return _ForecastResult()


class StatsForecastIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.rows = [
            {"unique_id": "series-a", "ds": f"2026-01-0{day}", "y": day}
            for day in range(1, 4)
        ]

    def test_info_does_not_require_optional_dependency(self):
        with patch.object(integration, "_STATSFORECAST_AVAILABLE", False):
            info = integration.statsforecast_tool()
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertFalse(info["available"])
        self.assertEqual(info["network"], "not used")

    def test_validation_fails_before_loading_optional_runtime(self):
        with patch.object(integration, "_forecast_components") as load:
            with self.assertRaises(ValueError):
                integration.statsforecast_tool(op="forecast", series=self.rows, horizon=0)
            with self.assertRaises(ValueError):
                integration.statsforecast_tool(
                    op="forecast",
                    series=[{"unique_id": "single", "ds": "2026-01-01", "y": 1}],
                )
        load.assert_not_called()

    def test_forecast_fails_explicitly_when_optional_package_is_missing(self):
        with patch.object(integration, "_STATSFORECAST_AVAILABLE", False):
            with self.assertRaisesRegex(RuntimeError, "optional `statsforecast` extra"):
                integration.statsforecast_tool(op="forecast", series=self.rows)

    def test_forecast_uses_bounded_explicit_rows_and_serializes_dates(self):
        model = _ForecastModel()
        components = (
            _ForecastRunner,
            lambda rows: rows,
            {name: (lambda **options: model) for name in integration._MODEL_NAMES},
        )
        with patch.object(integration, "_forecast_components", return_value=components):
            result = integration.statsforecast_tool(
                op="forecast", series=self.rows, model="autoarima", horizon=2, freq="D"
            )
        self.assertEqual(result["horizon"], 2)
        self.assertEqual(result["forecast"][0]["ds"], "2026-01-04")
        self.assertEqual(result["forecast"][0]["AutoARIMA"], 4.5)

    def test_seasonal_naive_requires_a_full_season(self):
        with patch.object(integration, "_forecast_components") as load:
            with self.assertRaisesRegex(ValueError, "requires at least 7 observations"):
                integration.statsforecast_tool(
                    op="forecast", series=self.rows, model="seasonalnaive", freq="D"
                )
        load.assert_not_called()


if __name__ == "__main__":
    unittest.main()
