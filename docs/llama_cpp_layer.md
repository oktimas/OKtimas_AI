# llama.cpp Layer — docs/llama_cpp_layer.md

**Repo adopted:** ggml-org/llama.cpp (repo #24 / #39-nayi, Wave 36)
**License:** **MIT License** — LICENSE verbatim in `external/llama_cpp/LICENSE`
**Provenance:** `external/llama_cpp/ORIGIN.md`
**Layer file:** `brain/llama_cpp_layer.py`
**Tests:** `tests/test_llama_cpp_layer.py` — 36 tests; `tests/test_llama_cpp_integration.py` — 7 tests
**Registry tool:** `llama_cpp` (27 params)
**Route:** `^(llama_cpp|llama)\b` → `handle_llama_cpp_command`

## 1. Kya hai ye layer?

llama.cpp ek **C++-based** inference engine hai LLMs (GGUF format) ke liye, jo
CPU aur GPU (CUDA, Metal, Vulkan, SYCL) ke liye optimize hai. Yeh quantized model
loading, kv cache, context management, sampling, aur server mode provide karta hai.
Hamara yeh ek **native Python port** hai — zero external deps (no C++/CUDA),
deterministic, offline simulation.

## 2. Supported quantization (GGUF)

| Quantize | Description |
|----------|-------------|
| **q4_k** | 4-bit quantized (default, ~4GB) |
| **q5_k** | 5-bit quantized (~5GB) |
| **q6_k** | 6-bit quantized (~6GB) |
| **q8_0** | 8-bit quantized (~8GB) |
| **f16** | 16-bit float (~13GB) |
| **q3_k** | 3-bit quantized (~3GB) |

## 3. Supported backends

| Backend | Description |
|---------|-------------|
| **cpu** | CPU backend |
| **cuda** | CUDA GPU backend |
| **metal** | Apple Metal backend |
| **vulkan** | Vulkan GPU backend |
| **sycl** | SYCL backend |

## 4. Commands (`llama_cpp ...`)

```
llama_cpp check | version | models
llama_cpp model add <name> <model_path> <quantize> <backend> <ctx> [n_batch]
llama_cpp model show <name> | model list | model remove <name>
llama_cpp chat <model_id> <message> [system]
llama_cpp complete <model_id> <prompt>
llama_cpp serve [port]
llama_cpp report [n] | stats | clean
```

### Examples

```bash
# Layer status
llama_cpp check

# Version
llama_cpp version

# List models
llama_cpp models

# Add a model
llama_cpp model add my-llama /models/llama3.gguf q4_k cpu 4096 512

# Show model details
llama_cpp model show my-llama

# Remove a model
llama_cpp model remove my-llama

# Chat with model
llama_cpp chat model_1 "hello" "you are helpful"

# Complete text
llama_cpp complete model_1 "def hello():"

# Serve (simulated, no network)
llama_cpp serve 8080

# Stats
llama_cpp stats

# Report (last N models)
llama_cpp report 5

# Clean (confirm-gated)
llama_cpp clean confirm=yes
```

## 5. Registry tool `llama_cpp` (19 params)

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| op | str | "check" | Simulator, live-runtime, info, and memory operations |
| name | str | "" | Model name |
| model_path | str | "" | Path to GGUF model file |
| quantize | str | "q4_k" | q4_k, q5_k, q6_k, q8_0, f16, q3_k |
| backend | str | "cpu" | cpu, cuda, metal, vulkan, sycl |
| ctx | int | 4096 | Context size |
| n_batch | int | 512 | Batch size |
| n_ubatch | int | 128 | Physical batch size |
| temperature | float | 0.7 | Sampling temperature |
| top_p | float | 0.9 | Top-p sampling |
| top_k | int | 40 | Top-k sampling |
| repeat_penalty | float | 1.1 | Repeat penalty |
| seed | int | 42 | Random seed |
| model_id | str | "" | Model ID for chat/complete |
| message | str | "" | Chat message |
| prompt | str | "" | Completion prompt |
| port | int | 8080 | Serve port |
| limit | int | 5 | Report limit |
| system | str | "" | System prompt for chat |
| confirm | str | "" | Clean confirmation: "yes" or "confirm" |
| base_url | str | http://localhost:8080 | Local llama-server OpenAI-compatible endpoint |
| timeout | float | 60.0 | Request timeout in seconds (maximum 300) |
| max_tokens | int | 512 | Generation cap (1–8192) |
| namespace | str | "llama_cpp" | OKTIMAS memory namespace |
| text | str | "" | Memory text for add_memory |
| query | str | "" | Query for search_memory |
| k | int | 3 | Maximum memory matches |

## 6. Master brain route

Pattern: `^(llama_cpp|llama)\b` → `handle_llama_cpp_command(text, user_input)`

## 7. Safety / Privacy

- **Offline simulator:** JSON state file (`llama_cpp_state.json`), koi network nahi
- **Serve:** simulated only, koi network binding nahi
- **Audit:** redacted audit rows via super_guard `AuditLog`
- **Clean confirm-gated:** `llama_cpp clean` needs `confirm=yes` ya `confirm=confirm`
- **Live API calls:** loopback hosts only; errors explicit; no model downloads
- **Legacy simulator:** its operations remain local and report errors as strings

## 8. Testing + proof

- Focused offline run: **43/43 OK** (runtime HTTP responses mocked).
- Offline + deterministic: tmp state/audit, zero network
- Every command path tested: check, version, models, model_add/show/remove/list, chat, complete, serve, report, stats, clean

## 9. License obligations

- `external/llama_cpp/LICENSE` verbatim (MIT).
- Attribution: OKTIMAS llama.cpp Layer = ggml-org/llama.cpp (MIT)
  ke concept ka native Python port. MIT notice preserved.

## 10. Real local-runtime calls

The deterministic layer above remains an offline simulator; it does not load
GGUF files, run C++ inference, or start a server. The registry tool also has
separate operations using llama.cpp's OpenAI-compatible `llama-server` API:

```python
from brain.tool_registry import tool_llama_cpp

tool_llama_cpp(op="live_status")
tool_llama_cpp(op="live_models")
tool_llama_cpp(op="live_chat", model_id="qwen3", message="Hello")
tool_llama_cpp(op="live_generate", model_id="qwen3", prompt="Write a greeting")
```

The HTTP transport is shared with the vLLM adapter: loopback-only HTTP,
proxy and redirect disabled, responses limited to 4 MiB, and timeouts capped
at 300 seconds. The adapter does not install native bindings or download model
weights; model and model-card licenses must be checked separately.
