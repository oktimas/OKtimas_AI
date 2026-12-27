# vLLM Layer — docs/vllm_layer.md

**Repo adopted:** vllm-project/vllm (repo #23 / #38-nayi, Wave 35)
**License:** **Apache-2.0** — LICENSE verbatim in `external/vllm/LICENSE`
**Provenance:** `external/vllm/ORIGIN.md`
**Layer file:** `brain/vllm_layer.py`
**Tests:** `tests/test_vllm_layer.py` — 33 tests; `tests/test_vllm_integration.py` — 7 tests
**Registry tool:** `vllm` (25 params)
**Route:** `^(vllm)\b` → `handle_vllm_command`

## 1. Kya hai ye layer?

vLLM ek **Python-based** high-throughput aur memory-efficient inference aur serving engine hai LLMs ke liye. Yeh PagedAttention, continuous batching, speculative decoding, aur OpenAI-compatible API server provide karta hai. Hamara yeh ek **native Python port** hai — zero external deps (no CUDA/torch), deterministic, offline simulation.

## 2. Supported quantization

| Quantize | Description |
|----------|-------------|
| **awq** | AWQ (4-bit weight-only quantization) |
| **gptq** | GPTQ (4-bit weight-only quantization) |
| **fp8** | FP8 (8-bit floating point) |
| **int8** | INT8 (8-bit integer) |
| **none** | No quantization (FP16/BF16) |

## 3. Commands (`vllm ...`)

```
vllm check | version | models
vllm model add <name> <base_model> <quantize> [tp] [pp] [block_size] [max_batch]
vllm model show <name> | model list | model remove <name>
vllm chat <model_id> <message> [system]
vllm complete <model_id> <prompt>
vllm serve [port]
vllm report [n] | stats | clean
```

### Examples

```bash
# Layer status
vllm check

# Version
vllm version

# List models
vllm models

# Add a model
vllm model add my-llama llama3 awq 2 1 16 256

# Show model details
vllm model show my-llama

# Remove a model
vllm model remove my-llama

# Chat with model
vllm chat model_1 "hello" "you are helpful"

# Complete text
vllm complete model_1 "def hello():"

# Serve (simulated, no network)
vllm serve 8000

# Stats
vllm stats

# Report (last N models)
vllm report 5

# Clean (confirm-gated)
vllm clean confirm=yes
```

## 4. Registry tool `vllm` (18 params)

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| op | str | "check" | Simulator, live-runtime, info, and memory operations |
| name | str | "" | Model name |
| base_model | str | "" | Base model (llama3, mistral, codellama, etc.) |
| quantize | str | "none" | awq, gptq, fp8, int8, none |
| tp | int | 1 | Tensor parallelism degree |
| pp | int | 1 | Pipeline parallelism degree |
| block_size | int | 16 | PagedAttention block size |
| max_batch | int | 256 | Max tokens per batch |
| max_model_len | int | 4096 | Max model context length |
| gpu_memory_util | float | 0.9 | GPU memory utilization |
| seed | int | 42 | Random seed |
| model_id | str | "" | Model ID for chat/complete |
| message | str | "" | Chat message |
| prompt | str | "" | Completion prompt |
| port | int | 8000 | Serve port |
| limit | int | 5 | Report limit |
| system | str | "" | System prompt for chat |
| confirm | str | "" | Clean confirmation: "yes" or "confirm" |
| base_url | str | http://localhost:8000 | Local vLLM OpenAI-compatible API endpoint |
| timeout | float | 60.0 | Request timeout in seconds (maximum 300) |
| max_tokens | int | 512 | Generation cap (1–8192) |
| namespace | str | "vllm" | OKTIMAS memory namespace |
| text | str | "" | Memory text for add_memory |
| query | str | "" | Query for search_memory |
| k | int | 3 | Maximum memory matches |

## 5. Master brain route

Pattern: `^(vllm)\b` → `handle_vllm_command(text, user_input)`

## 6. Safety / Privacy

- **Offline simulator:** JSON state file (`vllm_state.json`), koi network nahi
- **Serve:** simulated only, koi network binding nahi
- **Audit:** redacted audit rows via super_guard `AuditLog`
- **Clean confirm-gated:** `vllm clean` needs `confirm=yes` ya `confirm=confirm`
- **Live API calls:** loopback hosts only; errors explicit; no model downloads
- **Legacy simulator:** its operations remain local and report errors as strings

## 7. Testing + proof

- Focused offline run: **40/40 OK** (runtime HTTP responses mocked).
- Offline + deterministic: tmp state/audit, zero network
- Every command path tested: check, version, models, model_add/show/remove/list, chat, complete, serve, report, stats, clean

## 8. License obligations

- `external/vllm/LICENSE` verbatim (Apache-2.0).
- Attribution: OKTIMAS vLLM Layer = vllm-project/vllm (Apache-2.0)
  ke concept ka native Python port. Apache notice preserved.

## 9. Real local-runtime calls

The deterministic layer above remains an offline simulator; it does not run
vLLM, load model weights, or provide an API server. The `vllm` registry tool
also offers separate operations against a local vLLM OpenAI-compatible server:

```python
from brain.tool_registry import tool_vllm

tool_vllm(op="live_status")
tool_vllm(op="live_models")
tool_vllm(op="live_chat", model_id="Qwen/Qwen3-8B", message="Hello")
tool_vllm(op="live_generate", model_id="Qwen/Qwen3-8B", prompt="Write a greeting")
```

Only loopback HTTP hosts (`localhost`, `127.0.0.1`, or `::1`) are accepted.
Responses are capped at 4 MiB, request timeouts at 300 seconds, and generation
limits at 8192 tokens. The adapter uses Python's standard library; it does not
install the heavyweight CUDA/PyTorch engine or download models. Live calls are
mock-tested; a running vLLM server is still required for real inference.
