# Vendored chat templates

These `.jinja` files are copied from upstream model repositories for offline
prompt preview and deterministic tests. At runtime, the local tokenizer's own
`apply_chat_template` is the source of truth.

| File | Upstream | License | Source |
|---|---|---|---|
| `qwen3.jinja` | Qwen/Qwen3-8B | Apache-2.0 (model weights) | https://huggingface.co/Qwen/Qwen3-8B/raw/main/tokenizer_config.json (`chat_template`) |
| `qwen3_coder.jinja` | Qwen/Qwen3-Coder-480B-A35B-Instruct | Apache-2.0 (model weights) | https://huggingface.co/Qwen/Qwen3-Coder-480B-A35B-Instruct/raw/main/chat_template.jinja |
| `qwen3_vl.jinja` | Qwen/Qwen3-VL-32B-Instruct | Apache-2.0 | https://huggingface.co/Qwen/Qwen3-VL-32B-Instruct/raw/main/chat_template.jinja |
| `kimi_k2.jinja` | moonshotai/Kimi-K2-Instruct | Modified MIT | https://huggingface.co/moonshotai/Kimi-K2-Instruct/raw/main/chat_template.jinja |
| `glm_45.jinja` | zai-org/GLM-4.5 | Apache-2.0 | https://huggingface.co/zai-org/GLM-4.5/raw/main/chat_template.jinja |
| `minimax_m2.jinja` | MiniMaxAI/MiniMax-M2 | MIT | https://huggingface.co/MiniMaxAI/MiniMax-M2/raw/main/chat_template.jinja |
| `molmo.jinja` | allenai/Molmo-7B-D-0924 | Apache-2.0 | https://huggingface.co/allenai/Molmo-7B-D-0924/raw/main/chat_template.jinja |
| `olmo.jinja` | allenai/OLMo-2-1124-7B-Instruct | Apache-2.0 | https://huggingface.co/allenai/OLMo-2-1124-7B-Instruct/raw/main/tokenizer_config.json (`chat_template`) |
| `internlm.jinja` | internlm/internlm3-8b-instruct | Apache-2.0 | https://huggingface.co/internlm/internlm3-8b-instruct/raw/main/chat_template.jinja |
| `granite_code.jinja` | ibm-granite/granite-20b-code-instruct | Apache-2.0 | https://huggingface.co/ibm-granite/granite-20b-code-instruct/raw/main/chat_template.jinja |
| `xlam.jinja` | Salesforce/xLAM-2-1b-fc-r | Apache-2.0 | https://huggingface.co/Salesforce/xLAM-2-1b-fc-r/raw/main/chat_template.jinja |
| `hermes_fc.jinja` | NousResearch/Hermes-2-Pro-Llama-3-8B (`tool_use`) | MIT | https://huggingface.co/NousResearch/Hermes-2-Pro-Llama-3-8B/raw/main/chat_template.json |
| `mistral.jinja` | mistralai/Mistral-Nemo-Instruct-2407 | Apache-2.0 | https://huggingface.co/mistralai/Mistral-Nemo-Instruct-2407/raw/main/tokenizer_config.json (`chat_template`) |

Notes:
- DeepSeek-V3.2 has no published chat template in the HF tokenizer config; the
  hub uses a native fallback and the local tokenizer wins at runtime.
- OpenAI gpt-oss uses the Harmony response format (no Jinja chat template).
- No upstream model weights are downloaded by this hub.
