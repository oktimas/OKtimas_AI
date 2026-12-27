# Marker PDF integration

OKTIMAS exposes an optional adapter for [datalab-to/marker](https://github.com/datalab-to/marker)
through the `marker` tool. The adapter does not vendor upstream code or install
Marker automatically. It uses an already-installed `marker_single` executable
for one local PDF/image at a time and forces Hugging Face/Transformers offline
mode. Output is returned on stdout; the adapter does not choose an output
directory or send documents to a remote service.

## License and model limits

Marker source code is Apache-2.0. Its `MODEL_LICENSE` is a separate modified
OpenRAIL-M license with use-based restrictions, including commercial revenue,
funding, and product-competition conditions. Review the upstream
[MODEL_LICENSE](https://github.com/datalab-to/marker/blob/master/MODEL_LICENSE)
for the intended use before downloading or using its weights. Model weights
are not included with OKTIMAS. This adapter does not establish that a specific
organization's use is eligible.

## Use

Install Marker separately only after reviewing its code, model, and dependency
licenses and confirming your Python/runtime compatibility:

```powershell
python -m pip install marker-pdf
```

Check availability without loading models:

```text
marker check
```

To run a conversion, review the model terms, set
`OKTIMAS_MARKER_MODEL_LICENSE_ACK=1`, and call the tool with `op="convert"` and
`approved=True`. Supported modes are `no_ocr` and `fast`; VLM-server modes,
LLM correction, model downloads, and remote inference are intentionally
disabled by this adapter. If required model files are not already cached,
offline conversion fails explicitly.

## Validation

`tests/test_marker_integration.py` mocks the CLI boundary. Tests do not install
Marker, download weights, or process a real document.
