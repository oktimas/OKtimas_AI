# StatsForecast local forecasting

The optional `statsforecast` extra enables forecast inference through the
official Python package; the forecast adapter does not download data or contact
external services.

```powershell
python -m pip install ".[statsforecast]"
```

The registered `statsforecast` tool accepts explicit observations shaped as
`unique_id`, `ds` (date string), and numeric `y` values. It supports AutoARIMA,
AutoETS, AutoTheta, Naive, and SeasonalNaive. Inputs are capped at 5,000 rows,
each series needs at least three observations, and the forecast horizon is
limited to 365 steps. SeasonalNaive also requires one full seasonal period.

Example:

```python
from brain.statsforecast_integration import statsforecast_tool

result = statsforecast_tool(
    op="forecast",
    series=[
        {"unique_id": "sales", "ds": "2026-01-01", "y": 12},
        {"unique_id": "sales", "ds": "2026-01-02", "y": 13},
        {"unique_id": "sales", "ds": "2026-01-03", "y": 14},
    ],
    model="autoarima",
    horizon=3,
    freq="D",
)
```

This is a direct client integration, not copied StatsForecast source. The
separate `statsforecast_integration` metadata/memory helpers do not themselves
run models; `statsforecast_tool` is the forecast entry point.
