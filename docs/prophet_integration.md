# Prophet local forecasting

The optional `prophet` extra enables the upstream Prophet Python package
without making it a required OKTIMAS dependency:

```powershell
python -m pip install ".[prophet]"
```

The registered `prophet` tool fits only the date/value observations supplied
by the caller and predicts up to 365 future periods. Inputs are capped at
5,000 rows and accepted frequencies are `D`, `H`, `W`, `MS`, `M`, `Q`, and
`Y`. It does not fetch external data or contact a service.

The adapter passes no arbitrary model configuration through the tool. Install
compatibility depends on the active Python/platform and the optional upstream
package; it has not been validated on every supported interpreter.
