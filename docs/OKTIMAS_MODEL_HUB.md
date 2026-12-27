# OKTIMAS Model Hub (20 repos)

Native integration for the 20 requested repos (verified 2026-12-04). No upstream
model weights are downloaded. Local Transformers loads require `confirm="yes"`
and use local cache only (`local_files_only=True` in the existing runtime).

## What was added

- `brain/model_hub/` — catalog, template renderer, tool-call dialects, runtime bridge, family adapters, agent frameworks.
- `brain/wave_repos_model_hub.py` — lazy registry wrapper (22 tools).
- `brain/tool_registry.py` — appended `BEGIN MODEL HUB REGISTRY` block.
- Tests: `tests/test_model_hub.py`, `tests/test_model_hub_agents.py`.
- Vendored official templates: `brain/model_hub/templates/*.jinja` + attribution.

## 20 repos

| Repo | License (verified) | Integration | OKTIMAS tool |
|---|---|---|---|
| openai/gpt-oss | Apache-2.0 | Native runtime + Harmony format | `model_hub_gpt_oss` |
| deepseek-ai/DeepSeek-V3.2 | MIT (code+weights) | Native runtime/template fallback + DeepSeek tool dialect | `model_hub_deepseek_v32` |
| QwenLM/Qwen3 | Apache-2.0 weights; repo has no root LICENSE | Native format/runtime (no upstream code copy) | `model_hub_qwen3` |
| MoonshotAI/Kimi-K2 | Modified MIT | Native format | `model_hub_kimi_k2` |
| zai-org/GLM-4.5 | Apache-2.0 | Native format | `model_hub_glm_45` |
| MiniMax-AI/MiniMax-M2 | MIT | Native format | `model_hub_minimax_m2` |
| QwenLM/Qwen3-Coder | Apache-2.0 weights; repo has no root LICENSE | Native coding format/FIM (no upstream code copy) | `model_hub_qwen3_coder` |
| QwenLM/Qwen3-VL | Apache-2.0 | Native VLM message builder | `model_hub_qwen3_vl` |
| allenai/molmo | Apache-2.0 | Native VLM/pointing format | `model_hub_molmo` |
| allenai/OLMo | Apache-2.0 | Native format | `model_hub_olmo` |
| InternLM/InternLM | Apache-2.0 | Native format | `model_hub_internlm` |
| ibm-granite/granite-code-models | Apache-2.0 | Native code format/FIM | `model_hub_granite_code` |
| SalesforceAIResearch/xLAM | Apache-2.0 | Native function-calling format | `model_hub_xlam` |
| NousResearch/Hermes-Function-Calling | MIT | Native function-calling format | `model_hub_hermes_fc` |
| openai/harmony | Apache-2.0 | Native Harmony encoder/parser | `model_hub_harmony` |
| mistralai/mistral-common | Apache-2.0 | Optional package + native [INST]/tool validator | `model_hub_mistral_common` |
| langchain-ai/deepagents | MIT | Optional upstream package + native plan/delegate/VFS fallback | `model_hub_deepagents` |
| agiresearch/AIOS | LICENSE file empty (NOASSERTION) | Native Agent-OS kernel only; no upstream code copied | `model_hub_aios` |
| sentient-agi/ROMA | README says Apache-2.0, no LICENSE file | Native recursive plan/execute/verify only; no upstream code copied | `model_hub_roma` |
| SalesforceAIResearch/AgentLite | Apache-2.0 | Native planner+task-graph+executor | `model_hub_agentlite` |

## Usage

```python
from brain.tool_registry import run_tool

run_tool("model_hub", op="status")
run_tool("model_hub", op="recommend", query="fix a python repo bug")
run_tool("model_hub_qwen3", op="template", messages='[{"role":"user","content":"Salaam"}]')
run_tool("model_hub_qwen3_coder", op="fim", prefix="def add(a,b):\n    return ", suffix="\n")
run_tool("model_hub_harmony", op="encode", messages='[{"role":"user","content":"Hi"}]', reasoning_effort="high")
run_tool("model_hub_deepseek_v32", op="parse", text="<｜tool▁calls▁begin｜>...")
run_tool("model_hub_aios", op="submit", name="echo", action="tool", payload='{"tool":"echo","args":{"text":"hi"}}')
```

## Safety / limits

- No weights downloaded. No remote endpoint calls unless `allow_remote=True`.
- Local inference requires existing local HF cache/disk model and `confirm="yes"`.
- `mistral_common` Python package is not installed in this env; native validator works, upstream tokenizer validation is optional.
- AIOS/ROMA: architecture implemented natively because upstream license evidence is missing/empty; do not treat as vendored upstream code.
- gpt-oss Harmony is implemented as native encoder/parser (format-level), not a model-weight download.
