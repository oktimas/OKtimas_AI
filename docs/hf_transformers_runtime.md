# Hugging Face Transformers local runtime

The existing [Transformers layer](./transformers_layer.md) is a deterministic,
pure-Python architecture demo; it does not load upstream model weights. The
separate `brain/hf_transformers_runtime.py` adapter provides actual inference
through Hugging Face Transformers when the SDK, PyTorch, and a model already
available on disk or in the local Hugging Face cache.

The adapter exposes three registry tools:

- `hf_transformers_info` reports SDK and PyTorch installation/version state.
- `hf_transformers` runs text generation, text-to-text generation, or text
  classification. First-time model loading requires `confirm="yes"`.
- `hf_transformers_clear_cache` releases the one cached model.

Example registry call:

```python
from brain.tool_registry import run_tool

result = run_tool(
    "hf_transformers",
    model_id="C:/models/local-model",
    task="text-generation",
    text="Explain attention briefly.",
    confirm="yes",
)
```

Model loading always sets `local_files_only=True` and `trust_remote_code=False`.
The adapter never downloads weights, runs remote model code, or records prompts.
Input and generated-token counts are bounded; inference uses deterministic
generation by default and a single-model cache to limit retained memory.

## Runtime compatibility

The workspace's Python environment is 3.15.0, while upstream's current
`setup.py` enumerates supported Python versions 3.11–3.14. Therefore
`transformers` is not added to the base dependency manifest or lock until
Python 3.15 compatibility is verified. In the current environment PyTorch
2.15.0+cpu is installed, but the `transformers` package and model weights are
not. Tests mock the upstream API and verify the no-network, no-remote-code
contract; they do not prove live model inference. Install an upstream-supported
Python/runtime combination before adding the optional SDK to the project lock.

Upstream license: Apache-2.0. The repository's existing copy of the license and
provenance are preserved in `external/transformers/`; no upstream source files
were vendored by this adapter.
