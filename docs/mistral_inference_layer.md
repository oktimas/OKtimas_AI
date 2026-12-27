# Mistral Inference adapter

`mistral-inference` is an Apache-2.0 library for running Mistral model
checkpoints. Its upstream repository is archived and the README notes that
installation currently requires GPU-oriented `xformers` dependencies. OKTIMAS
therefore does not add it to the base requirements, install it, or fetch
weights.

The adapter in `brain/mistral_inference_integration.py` uses the upstream
`MistralTokenizer`, `Transformer.from_folder`, and `generate` APIs when the
library is installed in a compatible environment. It accepts only a local
model directory and tokenizer file, disables remote download paths by design,
requires explicit confirmation before loading weights, and keeps at most one
loaded model in memory. `model_license_confirmed=True` is an operator
acknowledgment, not proof of rights or legal advice; model licenses differ by
checkpoint (the upstream README calls out special terms for Codestral and
Mistral Large 2).

Registry tools:

- `mistral_inference_info`
- `mistral_inference_chat`
- `mistral_inference_clear_cache`

```python
from brain.tool_registry import run_tool

result = run_tool(
    "mistral_inference_chat",
    model_dir="C:/models/mistral-checkpoint",
    prompt="Explain mixture-of-experts briefly.",
    confirm_load="yes",
    model_license_confirmed=True,
)
```

Mock tests cover API wiring, license acknowledgment, local path constraints,
and loading confirmation. Live inference remains unverified because the
upstream package and compatible GPU/model environment are not installed.
