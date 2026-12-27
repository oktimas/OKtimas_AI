# Qwen3 model-family adapter

Qwen3 is a family of open-weight language models, not a standalone Python
runtime package. OKTIMAS reuses the local Hugging Face Transformers adapter in
`brain/hf_transformers_runtime.py`; it does not vendor Qwen3 source code or
download model weights.

The Qwen3 repository has no root `LICENSE` file. Its README says open-weight
models are Apache-2.0 and directs users to each Hugging Face model repository
for the license. Check the selected model card before obtaining or using its
weights; a family-level statement is not a substitute for that model-specific
license.

## Registry

- `qwen3_get_info` reports upstream, license caveat, and local runtime status.
- `qwen3` accepts `op="info"` or `op="chat"`.
- `qwen3_chat` uses the selected tokenizer's official `apply_chat_template`,
  including the optional `enable_thinking` setting.

Example using a model that is already on disk:

```python
from brain.tool_registry import run_tool

result = run_tool(
    "qwen3_chat",
    model_id="C:/models/Qwen3-local",
    messages=[{"role": "user", "content": "Explain recursion briefly."}],
    enable_thinking=False,
    confirm="yes",
)
```

The adapter passes `local_files_only=True` and `trust_remote_code=False`, caps
input/output sizes, and requires confirmation before loading model weights.
It sends no prompts over the network. Qwen3's README specifies
`transformers>=4.51.0`; OKTIMAS currently runs Python 3.15 while upstream
Transformers currently enumerates Python 3.11–3.14 support, so that SDK
dependency remains uninstalled/unpinned pending compatibility verification.

Tests use a mocked Transformers interface to verify chat-template arguments
and local-only loading. Live inference is not verified: the SDK and model
weights are not present in the current environment.
