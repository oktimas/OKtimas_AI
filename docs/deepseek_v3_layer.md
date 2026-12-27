# DeepSeek-V3 integration

DeepSeek-V3 is a 671B-parameter Mixture-of-Experts model with 37B activated
parameters per token and a 128K context window. OKTIMAS does not vendor the
upstream implementation, install model-serving packages, or download weights.
Its adapter reuses the existing loopback-only vLLM integration, so a separate
vLLM server must already be running with a DeepSeek-V3 checkpoint loaded.

## Registry

- `deepseek_v3` supports `op="info"`, `op="status"`, and `op="chat"`.
- `deepseek_v3_info` reports upstream, license, model, and runtime metadata
  without contacting a server.
- `deepseek_v3_chat` sends a request through the existing local vLLM adapter.
  Supply the model ID/alias that the vLLM server exposes.

```python
from brain.tool_registry import run_tool

response = run_tool(
    "deepseek_v3_chat",
    model_id="deepseek-v3-local",
    message="Summarize the difference between MoE and dense models.",
)
```

The request uses the vLLM adapter's loopback-only endpoint validation,
proxy/redirect protections, response limits, and error handling. Chat content
is sent to the local vLLM server, not directly to DeepSeek's hosted API. No
server or model weights were available here, so live inference has not been
verified.

## License and attribution

The upstream code license is MIT (`LICENSE-CODE`, copyright 2023 DeepSeek).
The model weights have a separate DeepSeek License Agreement
(`LICENSE-MODEL`) with use-based restrictions in Attachment A. These cover,
among other things, unlawful use, military use, exploitation or harm of
minors, certain harmful disinformation, unauthorized personal data use,
harassment, high-impact fully automated decisions, and discriminatory or
exploitative uses. Review the current license and the selected checkpoint's
model card before using or redistributing weights. The model license governs
the weights and their derivatives; no weights or upstream source were copied
into OKTIMAS.

The model license is not an MIT license. This integration does not grant
rights to the model weights, determine whether a particular use complies, or
provide legal advice.
